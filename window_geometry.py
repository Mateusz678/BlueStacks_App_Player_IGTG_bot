from pathlib import Path
from PIL import Image
from log_output import log

def scale_image(image_path, window_height, base_height=1031, technical_logs=1):
    image = Image.open(image_path).convert("RGB")
    # print(image)
    scale = window_height / base_height
    # print(scale)
    if abs(scale - 1) > 0.01:
        new_size = (
            round(image.width * scale),
            round(image.height * scale)
        )
        # print(new_size)
        if technical_logs == 1:
            log(f"Size of image: {image_path} will be by {scale}. New size: {new_size}")
        image = image.resize(new_size, Image.Resampling.LANCZOS)
    else:
        image = image
        if technical_logs == 1:
            log(f"Size of image: {image_path} does not need to be scaled. Size: {image.size}")
    
    return image

# y = get_bluestacks_geometry()["height"]
# print(y)
# y_images = 1031
# scaled_image = scale_image(GDA_OP_TIH_BANNER_IMAGE, window_height=y, base_height=1031)
# print(scaled_image)

