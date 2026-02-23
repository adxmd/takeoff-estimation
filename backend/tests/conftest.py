import numpy as np
import pytest


@pytest.fixture
def synthetic_image() -> np.ndarray:
    image = np.full((200, 200), 255, dtype=np.uint8)
    image[40:60, 50:70] = 0
    image[120:140, 130:150] = 0
    return image


@pytest.fixture
def synthetic_template() -> np.ndarray:
    template = np.full((20, 20), 255, dtype=np.uint8)
    template[:, :] = 0
    return template
