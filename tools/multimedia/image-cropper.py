#!/usr/bin/env python3
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional, cast

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from utils import *

HELP = f"""{FLYellow}IMAGE CROPPER{CRst}

Apply the same pixel crop rectangle to all images in a directory.

{FLYellow}Requirements:{CRst}
  opencv-python, numpy.

{FLYellow}Usage:{CRst}
  python image-cropper.py [DIRECTORY]
"""

if TYPE_CHECKING:
    import numpy.typing as npt
    ImageArray = npt.NDArray[Any]
else:
    ImageArray = Any

@dataclass
class Image:
	original_image: Optional[ImageArray] = None
	cropped_image: Optional[ImageArray] = None
	image_name: str = ""

class Region:
	x1 : int = 0
	y1 : int = 0
	x2 : int = 0
	y2 : int = 0
	def __init__(self, x1:int, y1:int, x2:int, y2:int):
		self.x1 = x1
		self.y1 = y1
		self.x2 = x2
		self.y2 = y2
		pass
	# def __init__(self, coord1 : tuple[int, int], coord2 : tuple[int, int]):
	# 	self.x1 = coord1[0]
	# 	self.y1 = coord1[1]
	# 	self.x2 = coord2[0]
	# 	self.y2 = coord2[1]
	# 	pass


#============ 代码主体部分 ===========
#* 为了支持 UTF-8 路径，（Python 的 OpenCv 不支持用locale强制支持utf-8）
def imread_unicode(path: str | Path, flags: int | None = None) -> ImageArray | None:
	"""Decode an image from a path that may contain non-ASCII characters."""
	import cv2
	import numpy as np

	p = Path(path)
	data = np.fromfile(p, dtype=np.uint8)   # 支持中文路径
	img = cv2.imdecode(data, cv2.IMREAD_REDUCED_GRAYSCALE_8 if flags is None else flags)
	return img

def imwrite_unicode(path: str | Path, img: ImageArray, params: list[int] | None = None) -> bool:
	"""Encode an image using the destination extension and write its bytes."""
	import cv2

	p = Path(path)
	ok, buf = cv2.imencode(p.suffix, img, params or [])
	if not ok:
		return False
	with open(p, "wb", opener=Paths.output_opener) as stream:
		stream.write(memoryview(buf))
	return True

def load_images_from_directory(directory : str) -> list[Image]:
	import cv2

	images: list[Image] = []
	if not os.path.isdir(directory):
		return images

	valid_exts = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
	for name in Progress.track(sorted(os.listdir(directory)), "Reading images", "entry", label=str):
		_, ext = os.path.splitext(name)
		if ext.lower() not in valid_exts:
			continue
		path = os.path.join(directory, name)
		mat = imread_unicode(path, cv2.IMREAD_UNCHANGED)
		if mat is None:
			continue
		img = Image()
		img.original_image = cast(ImageArray, mat)
		img.image_name = name
		images.append(img)

	return images

def crop_image(img: Image, region: Region) -> None:
	if img.original_image is None:
		return
	original_image = cast(ImageArray, img.original_image)
	h, w = original_image.shape[:2]
	x1 = max(0, min(region.x1, w))
	y1 = max(0, min(region.y1, h))
	x2 = max(0, min(region.x2, w))
	y2 = max(0, min(region.y2, h))
	if x2 <= x1 or y2 <= y1:
		Progress.write(f"{FLRed}Invalid crop region for image {img.image_name}. Skipping cropping.{CRst}")
		return
	img.cropped_image = original_image[y1:y2, x1:x2].copy()

def save_cropped_image(img: Image, output_dir: str) -> None:
	if img.cropped_image is None or not img.image_name:
		return
	output_path = os.path.join(output_dir, img.image_name)
	try:
		imwrite_unicode(output_path, img.cropped_image)
	except FileNotFoundError:
		# Direct callers may omit the batch's initial directory creation.
		Paths.create_output_directory(output_dir)
		imwrite_unicode(output_path, img.cropped_image)


def main() -> int:
    """Read one crop rectangle and apply it to the selected folder."""
    Console.initialize_ansi_output()
    parser = Console.argument_parser(HELP)
    parser.add_argument("directory", nargs="?")
    args = parser.parse_args()
    try:
        import cv2  # noqa: F401
        import numpy  # noqa: F401
    except ImportError as exc:
        print(f"{FLRed}Cannot load image libraries: {exc}{CRst}", file=sys.stderr)
        print("Install with: python -m pip install opencv-python numpy", file=sys.stderr)
        return 1
    Console.print_banner("IMAGE CROPPER")

    if args.directory:
        input_directory = Paths.resolve_path(args.directory, Path.cwd())
    else:
        input_directory = Input.resolve_input_path("", prompt="Enter input directory", path_type="dir")
    if not os.path.isdir(input_directory):
        print(f"{FLRed}Invalid input directory path. EXIT...{CRst}\n")
        return 1

    output_directory = Input.prompt(f"{FLYellow}Enter output directory: {CRst}")
    if not output_directory:
        print(f"{FLRed}Invalid output directory path. EXIT...{CRst}\n")
        return 1
    if not os.path.exists(output_directory):
        print(f"{FLYellow}Output path does not exist, create it? (y/n, default: y): {CRst}")
        confirm = input().strip().lower() or "y"
        if confirm != "y":
            print(f"{FLRed}Output directory does not exist. EXIT...{CRst}\n")
            return 1
        else:
            try:
                Paths.create_output_directory(output_directory)
                print(f"{FLGreen}Output directory created successfully. ({output_directory}){CRst}\n")
            except Exception as e:
                print(f"{FLRed}Failed to create output directory: {e}. EXIT...{CRst}\n")
                return 1

    crop_x1 = Input.input_number("Enter crop rectangle x1", allow_float=False)
    crop_y1 = Input.input_number("Enter crop rectangle y1", allow_float=False)
    crop_x2 = Input.input_number("Enter crop rectangle x2", allow_float=False)
    crop_y2 = Input.input_number("Enter crop rectangle y2", allow_float=False)
    crop_rectangle = Region(int(crop_x1), int(crop_y1), int(crop_x2), int(crop_y2))

    images = load_images_from_directory(input_directory)
    for img in Progress.track(images, "Cropping", "image", label=lambda image: image.image_name):
        crop_image(img, crop_rectangle)
        save_cropped_image(img, output_directory)

    print(f"Processed {len(images)} images.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        Console.print_keyboard_interrupt_message_and_exit()
