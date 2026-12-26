# Snorca CM v1.3 for Apple Silicon

This branch produces an Actions build of Snorca CM with Mix Lab 1.11.0.
Use macOS 15 or later on Apple Silicon. The build has an ad-hoc signature
and no Apple notarization. The workflow can read the repository and cannot
publish a release. Download the ZIP from a successful run and check the
supplied SHA256SUMS file before unpacking.

## How to review the sources

Run `python3.13 ci/snorca13/sources.py /tmp/snorca13-inspect` on a Mac
with Xcode and curl. Choose a new directory. Inspect the resulting
`portable` directory and its `SOURCE_FILES.json`. This command stops
before the build and does not install the application.

* The base consists of the three code directories in the public Snorca CM
  v1.2 source. The older Mac ZIP supplies notices, documentation and
  two pinned AMS templates matching the Windows and Linux packages.
  It also supplies 13 pinned calibration and status images. Packaging
  verifies the names and SHA-256 hashes of all 2,611 UI images.
  The templates are static resources. The build does not send them to a printer.
* The selected upstream files come from the pinned Snapmaker Orca commit.
  The Connect distribution comes from the version and SHA-256 pins in
  that source. The Windows client in the shared resource tree is replaced
  with the arm64 client when packaging.
* Each JSON file under `changes` maps paths to text edits relative to the
  base. Read each sequence in order. A pair of integers copies lines from
  the base, starting at the zero-based first number and stopping before the
  second. Strings contain literal text with its line endings. A new file
  has only strings. This representation preserves CRLF, LF, and UTF-8
  without committing source archives or vendor executables. The artwork
  files are the original application icons and built-in interface examples.
* `inputs.json` fixes the hashes for changed files and the final sorted
  inventory. The verification includes all 17,481 build inputs before
  normalizing line endings on third-party patches. The native compiler
  cache is keyed by the input list and the Apple toolchain.
* `regression.py` creates its test walls from dimensions and uses the
  bundled calibration pattern. It compares the stored settings and
  checks recipe, tool, ratio, height and multiplicity in the G-code.
  The window probe uses a synthetic cube created during the importer test.
  Inspect the recorded window result separately from the CLI assertions.
  An extracted ZIP must show the editor on a clean launch, with the cube,
  and when reopening the saved profile. Each process must exit normally
  when asked to quit. A window size alone is insufficient.

* The Japanese and English offline guides include a new section on
  transparent walls and the role of substrate contact. The previous
  illustrated reference remains available at its original anchors.
* The coating check builds a sloped face on a procedural coupon. It
  samples toolpaths for both mixed materials across three sections and
  15 layers. It compares two unpainted coupons with identical material
  assignments, one with a pending sublayer setting. See COAT_CHECK.json
  for the toolpath widths and estimated overlap in millimetres. A second
  series checks the actual Z moves in both passes of a clear layer with
  a solid or mixed interior and the lower bound on nozzle layer height.
  The two passes follow the same contour. The inner recipe is retained.

Use the application only after checking the printer, material assignments
and slicing settings. Printer communication and physical output are outside
the scope of the hosted tests. See the included licenses and notices.
