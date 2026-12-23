"""What plays first is liked better. So no version may be heard earlier, on the whole, than another."""
from paperband.listen.blind import there_and_back


def test_every_version_is_heard_twice_and_none_of_them_earlier():
    for n in range(2, 7):
        order = there_and_back(n)
        places = [[at for at, v in enumerate(order) if v == i] for i in range(n)]
        assert all(len(p) == 2 for p in places)
        assert len({sum(p) for p in places}) == 1
