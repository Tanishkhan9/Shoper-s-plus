from logic import auth
# import pytest

def test_email_validation():
    assert auth.is_valid_email("test@example.com") == True
    assert auth.is_valid_email("invalid-email") == False
    assert auth.is_valid_email("test@com") == False

def test_password_strength():
    assert auth.is_strong_password("Weak123") == False # No special char
    assert auth.is_strong_password("weakpassword!") == False # No caps/digits
    assert auth.is_strong_password("StrongP@ss123") == True

def test_registration_validation():
    # Should raise ValueError for invalid email
    try:
        auth.register_user("user1", "StrongP@ss123", "invalid")
        assert False, "Should have raised ValueError for invalid email"
    except ValueError as e:
        assert str(e) == "Invalid email format"

    # Should raise ValueError for weak password
    try:
        auth.register_user("user2", "weak", "test@example.com")
        assert False, "Should have raised ValueError for weak password"
    except ValueError as e:
        assert str(e) == "Password is not strong enough (min 8 chars, incl. upper, lower, digit, special)"

if __name__ == "__main__":
    # Manual run if pytest not available
    try:
        test_email_validation()
        print("✓ Email validation passed")
        test_password_strength()
        print("✓ Password strength passed")
        test_registration_validation()
        print("✓ Registration validation passed")
        print("\nAll auth tests passed!")
    except AssertionError as e:
        print(f"✗ Test failed: {e}")
    except Exception as e:
        print(f"✗ An error occurred: {e}")
