import zipfile, tarfile, tempfile
from pathlib import Path
from engine import main, compare_manifests

SAMPLE = {"left": {"x": {"mode": 420}}, "right": {"x": {"mode": 493}}}


def benchmark():
    with tempfile.TemporaryDirectory() as t:
        files = []
        for index in range(5):
            p = Path(t) / str(index)
            with zipfile.ZipFile(p, "w") as z:
                for name in "ab" if index != 3 else "ba":
                    z.writestr(
                        zipfile.ZipInfo(name, (2024 + int(index == 1), 1, 1, 0, 0, 0)),
                        name + "!" * int(index == 2),
                    )
            files.append(p)
        checks = [main([files[0], x]) for x in files[1:]]
        assert (
            checks[0]["timestamps_differ"]
            and checks[1]["changes"][0]["kind"] == "content"
            and checks[2]["order_changed"]
            and checks[3]["byte_identical"]
        )
        return dict(zip(["time", "content", "order", "control"], checks))


def test_tar():
    with tempfile.TemporaryDirectory() as t:
        paths = []
        for i in [1, 2]:
            path = Path(t) / str(i)
            with tarfile.open(path, "w") as f:
                member = tarfile.TarInfo("x")
                member.uid = i
                f.addfile(member)
            paths.append(path)
        assert main(paths)["changes"][0]["fields"]["uid"] == [1, 2]


def test_missing():
    assert compare_manifests({"x": {}}, {})["changes"][0]["kind"] == "removed"
