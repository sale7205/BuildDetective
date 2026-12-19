"""Compare files by content and archive metadata without extraction."""

import hashlib, zipfile, tarfile
from pathlib import Path


def digest(f):
    return hashlib.file_digest(f, "sha256").hexdigest()


def manifest(name):
    p = Path(name)
    rows = {}

    def add(k, info):
        if k in rows:
            raise ValueError(f"Duplicate member {k}")
        rows[k] = info

    if p.is_dir():
        for x in sorted(p.rglob("*")):
            k = x.relative_to(p).as_posix()
            if x.is_symlink():
                add(k, dict(link=str(x.readlink())))
            elif x.is_file():
                with x.open("rb") as f:
                    add(k, dict(sha256=digest(f), mode=x.stat().st_mode & 0o7777))
    elif zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            for x in z.infolist():
                with z.open(x) as f:
                    add(
                        x.filename,
                        dict(
                            sha256=digest(f),
                            time=list(x.date_time),
                            mode=x.external_attr,
                            compression=x.compress_type,
                        ),
                    )
    elif tarfile.is_tarfile(p):
        with tarfile.open(p) as t:
            for x in t:
                info = dict(
                    time=x.mtime,
                    mode=x.mode,
                    uid=x.uid,
                    gid=x.gid,
                    kind=x.type.decode("ascii", "replace"),
                    link=x.linkname,
                )
                if x.isfile():
                    with t.extractfile(x) as f:
                        info["sha256"] = digest(f)
                add(x.name, info)
    else:
        with p.open("rb") as f:
            add("file", dict(sha256=digest(f)))
    return rows


def compare_manifests(
    left: dict[str, dict], right: dict[str, dict]
) -> dict[str, object]:
    """Compare maps of member names to SHA-256 and metadata fields."""
    changes = []
    for k in sorted(left.keys() | right.keys()):
        if k not in left or k not in right:
            changes.append(dict(path=k, kind="added" if k in right else "removed"))
            continue
        a, b = left[k], right[k]
        diff = {
            field: [a.get(field), b.get(field)]
            for field in sorted(a.keys() | b.keys())
            if a.get(field) != b.get(field)
        }
        if diff:
            changes.append(
                dict(
                    path=k,
                    kind="content"
                    if {"sha256", "link", "kind"} & diff.keys()
                    else "metadata",
                    fields=diff,
                )
            )
    return dict(
        changes=changes,
        order_changed=list(left) != list(right) and left.keys() == right.keys(),
        timestamps_differ=any("time" in x.get("fields", {}) for x in changes),
    )


def main(args):
    if len(args) != 2:
        raise ValueError("LEFT RIGHT")
    report = compare_manifests(*(manifest(p) for p in args))
    if all(Path(p).is_file() for p in args):
        with open(args[0], "rb") as a, open(args[1], "rb") as b:
            report["byte_identical"] = digest(a) == digest(b)
        report["unexplained_difference"] = (
            not report["byte_identical"]
            and not report["changes"]
            and not report["order_changed"]
        )
    return report


TOOLS = [compare_manifests]
