plaintext = 0x41
key = 0x23

ciphertext = plaintext ^ key
recovered = ciphertext ^ key

print("Plaintext:", hex(plaintext))
print("Key:", hex(key))
print("Ciphertext:", hex(ciphertext))
print("Recovered:", hex(recovered))
