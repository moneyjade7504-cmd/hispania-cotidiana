"""Small shared image helpers."""


def composite(dst, im, x, y):
    """alpha_composite that tolerates images partly outside the destination."""
    sx, sy = max(0, -x), max(0, -y)
    x2, y2 = min(dst.width, x + im.width), min(dst.height, y + im.height)
    if x2 <= x + sx or y2 <= y + sy:
        return
    dst.alpha_composite(im, (x + sx, y + sy), (sx, sy, x2 - x, y2 - y))
