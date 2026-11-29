"""Smart Agriculture - Plant disease detection module.

Provides the full detection pipeline for farmers:
  validate_upload -> MobileNetV2 -> Gemini vision -> OpenAI vision -> fuse

The module is lazy: models and API calls only run on actual image uploads.
"""
