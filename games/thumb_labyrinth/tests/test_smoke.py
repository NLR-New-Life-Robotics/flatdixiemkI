
from thumb_labyrinth.main import gen_room

def test_smoke():
    r = gen_room(1)
    assert len(r) == 8 and len(r[0]) == 8
