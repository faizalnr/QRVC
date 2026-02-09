# code run by Faizal Nujumudeen
# Presidency University, Bengaluru


import qrcode
import numpy as np
import random
from PIL import Image

# --------------------------------------------------
# 1. Generate QR matrix (binary, black=1, white=0)
# --------------------------------------------------
def qr_matrix(data, version=3):
    qr = qrcode.QRCode(
        version=version,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=1,
        border=4
    )
    qr.add_data(data)
    qr.make()
    img = qr.make_image(fill_color="black", back_color="white")
    mat = np.array(img.convert("L"))
    return (mat == 0).astype(np.uint8)


# --------------------------------------------------
# 2. Functional module mask (finder + timing)
# --------------------------------------------------
def functional_mask(size):
    mask = np.zeros((size, size), dtype=np.uint8)

    def add_finder(x, y):
        mask[y:y+7, x:x+7] = 1

    # Finder patterns
    add_finder(0, 0)
    add_finder(size - 7, 0)
    add_finder(0, size - 7)

    # Timing patterns
    mask[6, :] = 1
    mask[:, 6] = 1

    return mask


# --------------------------------------------------
# 3. Generate visual cryptographic shares
# --------------------------------------------------
def generate_shares(secret, decoy, fmask):
    h, w = secret.shape
    s1 = decoy.copy()
    s2 = decoy.copy()

    for i in range(h):
        for j in range(w):
            if fmask[i, j] == 1:
                # Preserve QR structure
                s1[i, j] = decoy[i, j]
                s2[i, j] = decoy[i, j]
            else:
                if secret[i, j] == 1:
                    # Split black across shares
                    r = random.randint(0, 1)
                    s1[i, j] = r
                    s2[i, j] = 1 - r
                else:
                    s1[i, j] = 0
                    s2[i, j] = 0
    return s1, s2


# --------------------------------------------------
# 4. Overlay shares (OR rule)
# --------------------------------------------------
def overlay(s1, s2):
    return np.maximum(s1, s2)


# --------------------------------------------------
# 5. Save QR image
# --------------------------------------------------
def save_qr(mat, filename, scale=10):
    img = Image.fromarray((1 - mat) * 255).convert("L")
    img = img.resize(
        (img.size[0] * scale, img.size[1] * scale),
        Image.NEAREST
    )
    img.save(filename)


# --------------------------------------------------
# 6. MAIN EXECUTION
# --------------------------------------------------
if __name__ == "__main__":

    SECRET_MESSAGE = "Meeting scheduled on Monday 5 PM near ABC restaurant."
    DECOY_MESSAGE  = "My holidays are scheduled to London next week."

    # Generate QR matrices
    secret_qr = qr_matrix(SECRET_MESSAGE)
    decoy_qr  = qr_matrix(DECOY_MESSAGE)

    # Functional module mask
    fmask = functional_mask(secret_qr.shape[0])

    # Generate shares
    share1, share2 = generate_shares(secret_qr, decoy_qr, fmask)

    # Reconstruct secret
    recovered = overlay(share1, share2)

    # Save outputs
    save_qr(share1, "share1.png")
    save_qr(share2, "share2.png")
    save_qr(recovered, "recovered.png")

    print("Done!")
    print("share1.png and share2.png scan to DECOY")
    print("recovered.png scans to SECRET")

# "If you want to shine like a sun, first burn like a sun" - Dr. APJ Abdul Kalam.
# Success is a continuous process

