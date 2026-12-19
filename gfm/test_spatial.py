if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

from spatial_check import classify

cases = [
    ((1, 0, 0), 'excluded'),
    ((1, 255, 255), 'excluded'),
    ((255, 0, 0), 'mask_nodata'),
    ((0, 255, 1), 'class_nodata'),
    ((0, 0, 255), 'class_nodata'),
    ((0, 0, 0), 'classifiable'),
    ((0, 1, 1), 'classifiable'),
]
for args, expected in cases:
    assert classify(*args) == expected, args
for args in [(4, 0, 0), (0, 2, 0)]:
    try:
        classify(*args)
    except ValueError:
        continue
    raise AssertionError(f'Unsupported code accepted: {args}')
print('9 thematic coding checks passed')
