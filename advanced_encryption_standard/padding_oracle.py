import numpy as np
from tqdm import tqdm as tqdm
from advanced_encryption_standard.aes import AES


class Oracle:
    """
    Class representing oracle which inform if the padding decrypted message is correct

    Attributes:
        __aes: instance of advanced_encryption_standard class to decrypt message
    """

    def __init__(self, aes: AES):
        """
        Initializes the Oracle instance with advanced_encryption_standard class instance

        Args:
            aes: instance of advanced_encryption_standard class
        """
        self.__aes = aes

    def get_prophecy(self, ciphertext: np.array):
        """
       Handles the query to oracle raise an exception ic case of wrong padding in decrypted message

        Args:
            ciphertext: message to decrypt represented as numpy array
        """
        try:
            self.__aes.decode(ciphertext, "CBC")
            return True
        except Exception as e:
            if e.args[0] == "Wrong padding!":
                return False
            raise e


def padding_oracle_attack(oracle: Oracle, ciphertext: np.array) -> np.array:
    """
    Padding oracle attack which decrypt the massage encoded in Cipher Block Chain using messages form oracle

    Args:
        oracle: instance of Oracle which check correctness of the padding
        ciphertext: text to decode in the attack

    Returns:
        decoded text as numpy array
    """
    if ciphertext.size % 16 != 0 or ciphertext.size < 32:
        print("wrong format of ciphertext")
        return None

    length = ciphertext.size
    ciphertext_c = ciphertext.copy()

    # calculate the length of the padding
    good_padding = True
    i = length - 33
    while good_padding:
        i += 1
        ciphertext_c[i] = (ciphertext[i + 1] + 1)  # % (2 ** 8)
        good_padding = oracle.get_prophecy(ciphertext_c)
    padding_length = length - 16 - i

    plain_text = np.zeros(length - 16, dtype=np.uint8)
    plain_text[-padding_length:] = padding_length

    # iteratively decrypt the message
    curr_padding = padding_length
    curr_length = length
    for _ in tqdm(range(length // 16 - 1)):  # iterate over decrypted blocks,
        for k in range(curr_length - 16, curr_length - curr_padding)[::-1]:  # iterate over elements in the block

            # insert new enlarged padding
            cypher_text_c = ciphertext.copy()[curr_length - 32:curr_length]
            mask = np.ones(curr_length - k - 1, dtype=np.uint8) * ((curr_length - k) % (2 ** 8))
            cypher_text_c[k - curr_length + 17:-16] ^= (plain_text[k - 15: curr_length - 16] ^ mask)

            # check all possibilities for another entry, until it suits padding
            good_padding = False
            x = -1
            while not good_padding:
                x += 1
                cypher_text_c[k - curr_length + 16] = ciphertext[k - 16] ^ np.uint8(x)
                good_padding = oracle.get_prophecy(cypher_text_c)
            plain_text[k - 16] = np.uint8(curr_length - k) ^ np.uint8(x)

        curr_padding = 0
        curr_length = curr_length - 16

    return plain_text[:-padding_length]
