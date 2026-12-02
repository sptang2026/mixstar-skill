#!/usr/bin/env python3
"""Build a provider-neutral Mixstar image plan. No network or image generation."""

import json
import sys
from pathlib import Path

RATIOS = {"16:9", "9:16", "4:3", "3:4"}
RESOLUTIONS = {"1K", "2K", "4K"}
VARIATIONS = (
    "Use the strongest poster-worthy composition, without poster text.",
    "Use a different camera angle and emotional beat.",
    "Use a distinct lighting setup and blocking while staying faithful to the same scene.",
)


def required(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a non-empty string")
    return value.strip()


def optional(data, key):
    value = data.get(key, "")
    if not isinstance(value, str):
        raise ValueError(f"{key} must be a string")
    return value.strip()


def settings(data):
    ratio = required(data, "aspectRatio")
    resolution = required(data, "resolution")
    if ratio not in RATIOS:
        raise ValueError("aspectRatio must be 16:9, 9:16, 4:3 or 3:4")
    if resolution not in RESOLUTIONS:
        raise ValueError("resolution must be 1K, 2K or 4K")
    return ratio, resolution


def image_plan(prompt, references, ratio, resolution, index):
    return {
        "index": index,
        "prompt": prompt,
        "references": references,
        "requestedAspectRatio": ratio,
        "requestedResolution": resolution,
        "outputLayout": "single-independent-image",
    }


def build_plan(data):
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    operation = required(data, "operation")
    images = []
    if operation == "generate":
        portrait = required(data, "portrait")
        title = required(data, "movieTitle")
        character = required(data, "character")
        scene = required(data, "sceneDescription")
        year, actor = optional(data, "movieYear"), optional(data, "actor")
        mode, kind = required(data, "mode"), required(data, "sceneKind")
        if mode not in {"SURPRISE", "DIRECTOR"}:
            raise ValueError("mode must be SURPRISE or DIRECTOR")
        if kind not in {"actual", "original"}:
            raise ValueError("sceneKind must be actual or original")
        ratio, resolution = settings(data)
        count = data.get("numImages")
        if type(count) is not int or not 1 <= count <= 3:
            raise ValueError("numImages must be an integer from 1 to 3")
        movie = f'"{title}"' + (f" ({year})" if year else "")
        co_star = character + (f", portrayed by {actor}" if actor else "")
        premise = (
            f"Create a new cinematic image based on an authentic scene in {movie}. "
            "The uploaded person is newly inserted; this is not an existing film frame."
            if kind == "actual" else
            f"Create an original imagined interaction in the film world of {movie}; "
            "do not present this as an event from the original plot."
        )
        for index in range(count):
            prompt = " ".join((
                premise,
                f"SCENE: {scene}.",
                "The identity reference contains the uploaded person. Integrate that person "
                "as a new character with a faithful face match, retaining distinctive facial features.",
                f"Co-star: {co_star}, matching the original character, era, hairstyle, "
                "costume and visual language of the selected film.",
                "Both the uploaded person and the co-star must be visible and interacting naturally.",
                VARIATIONS[index],
                "Photorealistic cinematic lighting, authentic film color grading, detailed textures "
                "and natural 35mm film grain.",
                f"Target aspect ratio: {ratio}. Requested output quality: {resolution}, subject to tool capability.",
                "Avoid watermark, subtitles, text, signatures, date stamps, black bars, split screen, "
                "collage, solo shot and extra malformed faces.",
            ))
            images.append(image_plan(prompt, [{"role": "identity", "ref": portrait}],
                                     ratio, resolution, index + 1))
    elif operation in {"retake", "refine", "sheet"}:
        source = data.get("source")
        if not isinstance(source, dict):
            raise ValueError("source must describe the selected successful frame")
        frame = required(source, "image")
        ratio, resolution = settings(source)
        if operation == "retake":
            portrait = required(source, "portrait")
            images = [image_plan(required(source, "prompt"),
                                 [{"role": "identity", "ref": portrait}], ratio, resolution, 1)]
        elif operation == "refine":
            instruction = required(data, "instruction")
            include_identity = data.get("includeIdentity", False)
            if not isinstance(include_identity, bool):
                raise ValueError("includeIdentity must be a boolean")
            refs = [{"role": "edit-source", "ref": frame}]
            if include_identity:
                refs.append({"role": "identity", "ref": required(source, "portrait")})
            prompt = (f"Edit the reference frame as directed: {instruction}. "
                      "Preserve identities, costumes and film style unless instructed otherwise. "
                      f"Keep aspect ratio {ratio}; requested output quality {resolution}, "
                      "subject to tool capability.")
            images = [image_plan(prompt, refs, ratio, resolution, 1)]
        else:
            portrait = required(source, "portrait")
            title = required(source, "movieTitle")
            for index, angle in enumerate(("front", "profile", "back"), 1):
                prompt = (
                    f'Create the {angle} full-body costume reference for the uploaded subject in "{title}". '
                    "Match the subject identity to the identity reference and costume to the costume reference. "
                    "Show one person on a neutral background, full body including shoes. "
                    "Keep costume details consistent between views; use the correct visible face for this view, "
                    "with no face visible in the back view. No co-star, collage, text or watermark. "
                    f"Target aspect ratio 9:16; requested output quality {resolution}, subject to tool capability."
                )
                images.append(image_plan(prompt, [
                    {"role": "costume", "ref": frame},
                    {"role": "identity", "ref": portrait},
                ], "9:16", resolution, index))
    else:
        raise ValueError("operation must be generate, retake, refine or sheet")
    return {
        "operation": operation,
        "status": "planned-not-generated",
        "requestedCount": len(images),
        "images": images,
        "notes": ["Pass actual references to an available image tool; this JSON is not an image.",
                  "Record actual output parameters separately from requested parameters."],
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session", type=Path, help="User's UTF-8 session JSON")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.session.read_text(encoding="utf-8"))
        result = build_plan(data)
    except OSError:
        print("Cannot read the session file. Check its path and permissions.", file=sys.stderr)
        return 2
    except ValueError as error:
        print(f"Invalid generation plan: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
