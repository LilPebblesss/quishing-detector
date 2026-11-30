import cv2
import numpy as np

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_DIMENSION = 4096


class QRDecodeError(Exception):
    pass


def decode_qr_from_bytes(image_bytes: bytes) -> str:
    if not image_bytes:
        raise QRDecodeError("Empty image upload.")
    if len(image_bytes) > MAX_FILE_SIZE:
        raise QRDecodeError("Image file is too large.")
    np_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)
    if image is None:
        raise QRDecodeError("Invalid image file - it cannot be read.")
    height, width = image.shape[:2]
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise QRDecodeError("Image dimensions are too large.")
    detector = cv2.QRCodeDetector()
    data, points, _ = detector.detectAndDecode(image)
    if data:
        return data.strip()
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    data, points, _ = detector.detectAndDecode(thresh)
    if data:
        return data.strip()
    raise QRDecodeError("No QR code was detected in the image.")
