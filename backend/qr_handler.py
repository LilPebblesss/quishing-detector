
import cv2
import numpy as np


class QRDecodeError(Exception):

    pass


def decode_qr_from_bytes(image_bytes: bytes) -> str:

    np_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)

    if image is None:
        raise QRDecodeError("Invalid image file — it cannot be read.")

                                          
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
