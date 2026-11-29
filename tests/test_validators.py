from utils.validators import Validator


def test_valid_username():
    assert Validator.validate_username("public_profile")
    assert Validator.validate_username("@public.profile")


def test_invalid_username():
    assert not Validator.validate_username("")
    assert not Validator.validate_username("../admin")
    assert not Validator.validate_username("a" * 31)


def test_text_sanitizer():
    assert Validator.sanitize_text("<b>Hello</b>\nWorld") == "HelloWorld"
