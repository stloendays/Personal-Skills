# Operational Notes

## Transparent module rule

For any generated standalone module image:

- export as PNG when possible;
- keep the surrounding canvas transparent;
- avoid white or colored matte backgrounds unless the module itself is a card/panel;
- if the module includes a card, keep only the card opaque and the outer area transparent.

## Style consistency checklist

Before approving a module, compare it against the current deck style signature:

- same palette family
- same glow/shadow intensity
- same card geometry and radius family
- same line and divider weight
- same icon/illustration language
- same chart treatment and labeling style

If two modules feel like they came from different decks, regenerate the outlier.

## Assembly note

When recomposing transparent modules in PPTX, preserve alpha and avoid flattening them against a temporary white background.
