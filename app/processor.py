from rembg import remove
from .model import get_session

def remove_background(image_bytes: bytes):
    session = get_session()

    output = remove(
        image_bytes,
        session=session,
        alpha_matting=True,
        alpha_matting_foreground_threshold=240,
        alpha_matting_background_threshold=10,
        alpha_matting_erode_size=10
    )

    return output
