---
name: apple-app-icon-designer
description: Design Apple app icons and build editable Keynote layers or Liquid Glass Icon Composer documents.
---

# Apple App Icon Designer

Work to the requested endpoint. A concept can end with a sketch or a written
direction. A parts request should leave usable artwork. A finished icon should
leave an editable `.icon` and a preview. Include Xcode integration when requested.
Choose the next reversible design step when the brief leaves room to explore.

## Find the motif

Read the app's description or the relevant product screen. Identify the one
action or outcome someone should recognize on the Home Screen. For a refresh,
inspect the current icon and identify the silhouette or color people already
recognize. Copy selected reference documents and assets into a private working
directory before opening them. Keep the copies outside the shared skill.

For a family of icons built around animals, pair one concrete symbol of the
app's purpose with an animal whose pose, direction or outline relates to it.
For the owner's icon family, build both the animal and the functional motif
from existing Keynote shapes. Verify the shape names in the installed library
before proposing a pairing. Identify composites by their actual parts, such
as five copies of one line for a tally. Start with the animal facing left.
Respect motif exclusions and consider silhouettes already used by sibling apps.
When flipping
a pose, realign its feet or the object it carries, and preserve the meaning
of directional details such as clock hands.
Try changing the overlap or using negative space so the two read as one mark.
Start with a Keynote or Icon Composer palette swatch on the foreground or
background. Try a solid fill before judging whether a gradient improves the
silhouette. For alternative concepts, explain what each pairing communicates
and why the leading choice reads well at a small size. To explore a white-led
version, vary the foreground and background placement of white and the same
brand color in the default appearance, keeping system tint separate.

## Prepare editable parts

Use a new Keynote document or a working copy for layout. A square slide allows
the composition to carry into Composer. Search the shape library by object and
animal, try flips and scale changes, and keep an editable composite for revision.
Use other artwork only when the brief explicitly allows it.

Set each component's intended size, angle and internal spacing in Keynote.
Export shapes that share placement, color and depth as one graphic when
the owner expects to adjust them together.
For example, four parallel tally marks with fixed spacing can share one
graphic. Keep a crossing stroke separate when it needs its own fill or depth.
Split the parallel marks only when individual adjustment is part of the brief.
Keep the source shapes editable for later geometry changes.

For recolorable components, use an opaque neutral silhouette on transparency.
Choose white or black to suit the export workflow. Preserve intrinsic colors
or textures when they carry detail the design needs.

For Keynote PNG layers, duplicate the slide once per component, retain all
its shapes, set the background to No Fill, and export the working slides as PNGs
with transparency. Check the actual pixel dimensions, transparent margins and
visible content of each export. Keep the same canvas across layers so their
registration survives import. For vector originals, use SVG when supported.
Give the files meaningful names in back-to-front order. Leave the platform
mask, lighting, shadows and glass effects to Composer.

On a Mac, Keynote's AppleScript export can automate the per-slide PNG step.
With the working copy open in Keynote, use
`export workingDocument to exportFolder as slide images with properties {image format:PNG}`
inside its application block. Set `workingDocument` to the specific copy and
`exportFolder` to a fresh output path. Transparency comes from the slide
background. Inspect the alpha channel to catch an opaque or entirely empty layer.

With the handoff, identify where each shape came from, such as a Keynote library
shape, a supplied file, or an original drawing. Keep any unresolved permission
question available for the owner's pre-release decision. Continue requested
design trials with the owner's chosen materials.

## Assemble and check

Import each component as a named layer or work on a copy of the supplied
`.icon`. Set the recommended position in Composition and the intended color
or gradient in Fill. Check which appearances inherit or override it. Aim for
a finished layout on first open. Reserve scale or angle adjustments for
exceptions. If a control is unavailable, revise the component in the source
and replace its graphic while preserving registration.

Review placement offline first. For iOS, iPadOS and macOS, composite the
[square layout guide](assets/ios-layout-guide.svg) over a copy of the full
square preview, matching canvas edges. Use a local SVG-capable compositor.
For example, with ImageMagick and a 1024 px square preview:

```sh
magick preview.png path/to/ios-layout-guide.svg -compose over -composite review.png
```

The guide approximates centerlines, diagonals and circles from the
[public iOS 27 template preview](https://developer.apple.com/design/resources/images/thumbnails/Thumbnail-App-Icon-Template_2x.png).
Use them to judge optical centering, relative scale and breathing room around
the silhouette. For a new identity, also try a small circular crop and a
landscape composition to see which defining features will survive expansion.
Work on preview copies and preserve the project's enabled targets.

| Platforms | Canvas and offline check |
| --- | --- |
| iOS, iPadOS, macOS | Use the shared 1024 × 1024 grid. Inspect the rounded-square result at small sizes, including Dock size for Mac. |
| watchOS, visionOS | Fit the [circular guide](assets/circular-layout-guide.svg) to the full square canvas (1088 px for Watch, 1024 px for Vision). Check extremities against the circle and counterspaces at small size. Watch uses Composer; Vision also needs its layered depth preview when targeted. |
| tvOS | Recompose the foreground proportionally on an 800 × 480 background and use the [landscape guide](assets/tvos-layout-guide.svg). Its dashed inset illustrates the HIG example. Actual cropping varies with focus, layer depth and motion; test parallax on a targeted TV build or in Parallax Previewer. |

The circle and TV guides approximate the grid illustrations and TV safe-zone
example in the [App icons HIG](https://developer.apple.com/design/human-interface-guidelines/app-icons/).
Keep overlays in review images only. If the HIG changes, refresh the geometry
from Apple's figures or the matching [production template](https://developer.apple.com/design/resources/).
Use Composer's interactive Grid if offline checks leave placement unresolved.
Review clean native renders for supported targets. Label prospective-platform
geometry checks separately from native rendering or device verification.
Keep a shared silhouette and adjust a platform's layout when a key feature clips or disappears.

For a placement review, show the clean icon and its guide overlay side by
side, plus a native Home Screen-sized render. When comparing scale, spacing
or tilt, keep the palette and materials constant so the shapes can be judged
at a glance.

Start with a shared group for parts at the same depth with the same glass
treatment. Split groups where the overlap or material needs it. Adjust the
background, tint and translucency against the actual silhouette. When matching an icon family,
render copies of its existing icons and inspect which surface carries the accent color, how layers
are grouped, and the fill, translucency and shadow settings. Try those values
on the new artwork and check highlights and overlapping edges in the default
appearance at Home Screen size. Check dark, tinted and clear appearances where
supported. Inspect a Home Screen-sized preview for merged outlines, lost
details and weak contrast.

Open or render the saved document with the installed Apple tools. Compare
overlapping shapes with the source composition. A valid document can still
hide a foreground shape behind its backing layer. For command-line previews
on a Mac, the Icon Composer app bundled with the selected Xcode may include
an export tool. Check its help for supported arguments. For example:

```sh
composer="$(xcode-select -p)/../Applications/Icon Composer.app"
renderer="$composer/Contents/Executables/ictool"
"$renderer" MyIcon.icon --export-image --output-file Preview.png \
  --platform iOS --rendition Default --width 64 --height 64 --scale 1
```

Preserve Icon Composer's `icon.json` serialization when generating a document
or replacing an existing icon. Use a native save or a writer that reproduces
the reference file byte for byte on a no-op round trip. On macOS, Foundation
`JSONEncoder` with `.prettyPrinted` and `.sortedKeys` can match Composer's format.
Write the returned bytes directly so the writer controls the final newline.
Compare the candidate with the destination's original file using both a raw
diff and parsed JSON. Check that unchanged settings retain their original text
and that changes to layer order, assets and appearance match the design.

Before handoff, move and recolor a representative component on a copy and
render it again. Check that its shapes move together, internal spacing holds
and neighboring components keep their positions and fills. Deliver the
recommended composition and identify edits that require the source file.

When the owner accepts the composition and reserves color for a later pass,
apply the chosen artwork and transforms to the existing editable icon. Keep
the existing appearance settings as the starting point for handoff. Once the
owner shares the recolored document, compare it with that exact baseline and
render both at the same size and appearance. Keep intentional exceptions
such as an unusual hue or a guide crossing local to that design. Generalize
only recurring workflow gaps or preferences the owner identifies as shared.

When integration is requested, confirm the intended target selects the icon
and build it. Deliver the actual files produced and identify the appearances
and targets checked. If Composer rendering is unavailable, hand over the
layers with their order, placement and fill settings, and identify the
remaining visual check.

See Apple's [Icon Composer workflow](https://developer.apple.com/documentation/xcode/creating-your-app-icon-using-icon-composer)
for current canvas, export and integration guidance.
