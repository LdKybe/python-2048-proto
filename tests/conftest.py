"""テストで共通に使う部品。"""

import random

import pytest

from python2048.game import Game
from python2048.store import MemoryStore


@pytest.fixture
def new_seeded_game():
    """種を固定した乱数と、メモリーだけの保存先で、ゲームを作る関数。"""

    def create(seed=0, store=None):
        return Game(random.Random(seed), MemoryStore() if store is None else store)

    return create
