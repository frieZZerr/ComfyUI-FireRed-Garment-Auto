# FireRed Garment Auto — two references with automatic optional reference detection

## Install
1. Extract `ComfyUI-FireRed-Garment-Auto` into `ComfyUI/custom_nodes/`.
2. Copy `firered_optional_reference.png` into `ComfyUI/input/`.
3. Restart ComfyUI and load the updated workflow JSON.

## Use
- Reference Image is always active.
- Clothing Reference 2 is optional. Upload a real image to its Load Image node to activate it.
- If the neutral gray placeholder remains, the optional branch is automatically disabled.
- No checkbox or manual bypass is needed.

The optional-image node compares the input against the supplied uniform gray placeholder. A real uploaded image is passed to the second Qwen-VL classifier and Qwen edit conditioning; an unchanged placeholder is replaced with neutral gray and the second classifier flags are ignored.

This package has been checked for graph connectivity and Python syntax, but has not been run through a live ComfyUI generation.
