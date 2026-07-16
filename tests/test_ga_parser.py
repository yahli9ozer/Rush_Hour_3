import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from GA.parser import parse_instance_file


def test_parse_scp41_basic():
    parsed = parse_instance_file("scp41.txt")

    print("\n--- PARSED DATA SUMMARY ---")
    print("name:", parsed["name"])
    print("m:", parsed["m"])
    print("n:", parsed["n"])
    print("costs length:", len(parsed["costs"]))
    print("sets_to_elements length:", len(parsed["sets_to_elements"]))
    print("set_masks length:", len(parsed["set_masks"]))
    print("universe_mask bit_count:", parsed["universe_mask"].bit_count())
    print("first 10 costs:", parsed["costs"][:10])
    print("set 91 covers elements:", parsed["sets_to_elements"][90][:20])

    assert parsed["name"] == "scp41"
    assert parsed["m"] == 200
    assert parsed["n"] == 1000
    assert len(parsed["costs"]) == 1000
    assert len(parsed["sets_to_elements"]) == 1000
    assert len(parsed["set_masks"]) == 1000
    assert parsed["universe_mask"].bit_count() == 200

    # From your example:
    # element 1 in file -> element index 0 in Python
    # set 91 in file -> set index 90 in Python
    assert 0 in parsed["sets_to_elements"][90]

    print("test_parse_scp41_basic passed")


if __name__ == "__main__":
    test_parse_scp41_basic()