from src.utils import to_signed_16

COEFFS: list[int] = [0, 0, 1, 1, 2, 2, 3, 2, 1, -1, -2, -3, -3, -1, 1, 4]


def fir_reference_model(
    samples: list[int],
    coeffs: list[int] = COEFFS,
) -> list[int]:

    taps = len(coeffs)
    x_seq = [to_signed_16(x) for x in samples]
    h_seq = [to_signed_16(h) for h in coeffs]

    outputs: list[int] = []
    for n in range(len(x_seq)):
        acc = 0
        for k in range(taps):
            x_val = x_seq[n - k] if (n - k) >= 0 else 0
            product_16 = (h_seq[k] * x_val) & 0xFFFF
            acc = (acc + product_16) & 0xFFFF
        outputs.append(to_signed_16(acc))
    return outputs
