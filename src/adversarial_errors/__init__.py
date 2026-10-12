"""Adversarial half-stabilizer experiments for quantum BP decoders."""

from .affine import run_affine_binary_ensemble
from .codes import bb_code, color_code, named_code, surface_code
from .models import CSSCode
from .pairs import AdversarialPair, make_adversarial_pair

__all__ = [
    "AdversarialPair",
    "CSSCode",
    "bb_code",
    "color_code",
    "make_adversarial_pair",
    "named_code",
    "run_affine_binary_ensemble",
    "surface_code",
]

__version__ = "0.1.0"
