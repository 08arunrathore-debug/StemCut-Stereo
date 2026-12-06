from hypothesis import settings

# Reproducible generated contract examples; these are not quality benchmarks.
settings.register_profile("stemcut", derandomize=True, max_examples=100)
settings.load_profile("stemcut")
