# Concrete Quantity Calculator

Estimate material quantities for a rectangular beam, column, slab or isolated footing.
Run `python main.py`, choose an element, enter three dimensions in metres, then select a mix.
Invalid dimensions trigger another prompt. An unknown mix selection defaults to M20.

## Estimating model

Wet volume is the product of the three dimensions. The calculator multiplies it by
1.54 for dry volume and splits the result by volume in the following proportions.

| Mix | Cement | Sand | Aggregate |
| --- | ---: | ---: | ---: |
| M15 | 1 | 2 | 4 |
| M20 | 1 | 1.5 | 3 |
| M25 | 1 | 1 | 2 |

For a 5 m × 4 m slab, 0.15 m thick, wet volume is 3 m³. At M20, dry volume is
4.62 m³ and the cement share is 4.62 / 5.5 = 0.84 m³. Using 1,440 kg/m³ and
50 kg per bag gives 1,209.6 kg, or 24.19 bag equivalents on the report.
All constants are estimating assumptions. Structural design and concrete strength
verification are outside the scope of this educational tool.

## Development

Use Python 3.11 or newer. The application and its tests use the standard library.
Run `python -m unittest discover -v` in the repository root. GitHub Actions runs
the suite on Python 3.11 and 3.12 for pushes and pull requests.
