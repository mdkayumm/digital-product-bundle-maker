# Digital Product Bundle Maker

Digital Product Bundle Maker — plan, verify and promote a digital product
bundle on **any theme**, with **any number of items** per category.

This repo contains no images or bundle files. It holds the workflow, prompts,
verification scripts, captions and a promo-video template. The same steps
work for a new bundle on any theme.

Bengali version: [README.md](README.md). Bengali docs are in the repo root;
English docs are in `en/`.

## Workflow

1. **Fix the theme.** Copy `en/config.example.yaml` (or `config.example.yaml`
   for Bengali) to your own `config.yaml`. Write the theme, language, how
   many designs you want per category, and each format's native size. There
   is no rule that the number must be 50.
2. **Sample first.** Build one category, verify it fully, and only build
   the rest after approval. Decide style, mockup type and frames up front.
3. **Build at native size.** Build every design at its own format's native
   size. No cropping, stretching, blur fill, or upscaling a small image and
   calling it native. The same design at another size is not a new design.
4. **Check every file by eye.** Use `scripts/verify_bundle.py` for counts,
   sizes and exact duplicates. Then open every image at full size and look
   at it. Compare each mockup side by side with the master design.
   Full checklist: `en/templates/checklist.md`.
5. **One folder, one category.** Keep all files of a category in that
   category's single folder. Do not make a separate folder per batch.
6. **Promo video: research, then script, then video.**
   Write the script with `en/prompts/promo-script-template.md`. Make the
   video with voiceover and on-screen text, so it reads without sound.
   When a product is spoken about, that product's image comes to the front.
7. **Zip last, with permission.** Only after every category passes
   verification, and only with permission, make a single zip
   (`scripts/package_zip.py`).

## Example categories

Sizes in `en/config.example.yaml` are examples. Verify your own sizes
before building.

| Category | Example size | Aspect |
|---|---|---|
| Phone wallpaper | 1080 × 1920 | 9:16 |
| PC wallpaper | 1920 × 1080 | 16:9 |
| Tablet wallpaper | 2048 × 2732 | 3:4 |
| Poster | A3 / A4 print size | Landscape or portrait |
| Facebook cover | 1640 × 624 | incl. 820 × 312 |
| Reels cover | 1080 × 1920 | 9:16 |
| YouTube banner | 2560 × 1440 | 16:9 |
| T-shirt design and mockup | Design + matching mockup | Square |
| Sticker | Transparent PNG, white edge + A4 sheet | Separate files |

## Rules

- **Original artwork only.** No copied logo, character face, game or film
  screenshot, or poster copy. Inspiration from a style is fine; copying
  the real thing is not.
- **No religious symbol or disrespect.** No religious symbol may be used
  as a sign on a building, house or object, for any religion.
- **No guessed price or contact.** Leave price, page name and number blank
  when unknown. In captions write `[write the price here]`.
- **Replace only the failed file, keep the good work.** When verification
  rejects a file, replace only that one. Do not delete earlier good work.

## Price

Price depends on the market; this repo fixes no price. One example: for
Facebook sales in Bangladesh, 199 BDT at launch, then 299 BDT regular.
Set your own bundle's price yourself.

## Folders

```text
README.en.md                 this file (English)
README.md                    Bengali version
config.example.yaml          sample settings (Bengali)
en/
  config.example.yaml        sample settings (English)
  prompts/
    generation-prompts.md    image-prompt templates per category
    promo-script-template.md promo-video script template
  templates/
    caption-template.md      Facebook and Reels caption templates
    checklist.md             verification checklist
  examples/
    neon-sea-city-example.md a built bundle, as an example
prompts/                     Bengali prompt templates
templates/                   Bengali templates
scripts/
  verify_bundle.py           counts, sizes, exact duplicates
  make_contact_sheet.py      contact sheets for visual checking
  build_promo_video.py       promo video with zoom, fades and voice
  package_zip.py             one zip, after verification
examples/
  neon-sea-city-example.md   Bengali version of the example
```

## Running the scripts

```sh
python3 scripts/verify_bundle.py --bundle ./my-bundle --config config.yaml
python3 scripts/make_contact_sheet.py --bundle ./my-bundle --out ./sheets
python3 scripts/package_zip.py --bundle ./my-bundle --out bundle.zip --yes
```

For English script messages, set `BUNDLE_LANG=en`. Bengali is the default.

Building the promo video needs `ffmpeg` and `pango-view` for correct text
shaping. Details: see the comment at the top of
`scripts/build_promo_video.py`.

## License

MIT License. See the `LICENSE` file.
