from app.security.passwords import BcryptPasswordHasher

# Few rounds keep the test fast; the app uses the default of 12.
hasher = BcryptPasswordHasher(rounds=4)


def test_hash_is_bcrypt_and_verifies_only_the_right_password():
    password_hash = hasher.hash("correct horse")

    assert password_hash.startswith("$2b$04$")
    assert hasher.verify("correct horse", password_hash) is True
    assert hasher.verify("wrong horse", password_hash) is False
