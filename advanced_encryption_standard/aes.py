from typing import Union
import numpy as np
from advanced_encryption_standard.aes_cypher import AESCypher


class AES(AESCypher):
    """ 
    Class representing Advanced Encryption Standard code, designed to work on table of uint8.
    Three operation modes of encoding and decoding are available:
    ECB - Electronic Code Book
    CBC - Cipher Block Chain
    OFB - Output feedback
    """

    def __init__(self, key: Union[np.array, str]):
        """
        Initializes the advanced_encryption_standard instance with a key

        Args:
            key: key used in advanced_encryption_standard encryption, represented as bitstring or numpy array of 16 np.uint8
        """
        super().__init__(key)

    def encode(self, plain_text: np.array, mode: str) -> np.array:
        """
        Encode the plain_text using advanced_encryption_standard

        Args:
            plain_text: text to encode
            mode: operation mode: "ECB" - Electronic Code Book;  "CBC" - Cipher Block Chaining; "OFB" - Output feedback

        Returns:
            Encoded text
        """

        plain_tab = self.__divide_to_chunks(plain_text)
        length = plain_tab.shape[0]
        if mode == "ECB":
            cypher_tab = self.__code_ECB(plain_tab, length)
        if mode == "CBC":
            cypher_tab = self.__code_CBC(plain_tab, length)
        if mode == "OFB":
            cypher_tab = self.__code_OFB(plain_tab, length)
        return cypher_tab.reshape(-1)

    def decode(self, cypher_text: np.array, mode: str) -> np.array:
        """
        Decode the plain_text using advanced_encryption_standard

        Args:
            cypher_text: text to encode
            mode: operation mode: "ECB" - Electronic Code Book;  "CBC" - Cipher Block Chaining; "OFB" - Output feedback

        Returns:
            Decoded text
        """
        cypher_tab = cypher_text.reshape((-1, 16))
        if mode == "ECB":
            plain_tab = self.__decode_ECB(cypher_tab)
        if mode == "CBC":
            plain_tab = self.__decode_CBC(cypher_tab)
        if mode == "OFB":
            plain_tab = self.__decode_OFB(cypher_tab)
        return self.__combine_chunks(plain_tab)

    @staticmethod
    def __divide_to_chunks(message: np.array) -> np.array:
        """
        Divide message to chunks and add padding

        Args:
            message: numpy array of any shape

        Returns:
            Numpy array of chunks with length 16
        """
        length = message.size // 16 + 1
        chunks_tab = np.zeros((length, 16), dtype=np.uint8)
        if length > 1:
            chunks_tab[:length - 1] = (message.reshape(-1)[:(length - 1) * 16]).reshape(((length - 1), 16))
        rest_el = (16 * length - message.size)
        chunks_tab[length - 1, :-rest_el] = message.reshape(-1)[(length - 1) * 16: length * 16 - rest_el]
        chunks_tab[length - 1, -rest_el:] = np.ones(rest_el) * rest_el
        return chunks_tab

    @staticmethod
    def __combine_chunks(chunks_tab):
        """
        Combine chunks to message and check padding and remove it

        Args:
            chunks_tab: numpy array of chunks with length 16

        Returns:
            one dimensional numpy array
        """
        message = chunks_tab.reshape(-1)
        pad_len = int(message[-1])
        # I work with uint8, so to make sure that overflow work as expected
        if np.any(message[-pad_len:] != np.uint8(pad_len)):
            raise Exception("Wrong padding!")
        return message[:-pad_len]

    def __code_ECB(self, plain_tab: np.array, length: int) -> np.array:
        """
        Encode the plain_text using advanced_encryption_standard in Electronic Code Book  operation mode

        Args:
            plain_tab: array of text chunks
            length: number of chunks

        Returns:
            Array of encoded chunks
        """
        cypher_tab = np.zeros(plain_tab.shape, dtype=np.uint8)
        for i in range(length):
            cypher_tab[i] = self.code_chunk(plain_tab[i])
        return cypher_tab

    def __decode_ECB(self, cypher_tab: np.array) -> np.array:
        """
        Decode the plain_text using advanced_encryption_standard in Electronic Code Book  operation mode

        Args:
            cypher_tab: array of text chunks

        Returns:
            Table of decoded chunks
        """
        plain_tab = np.zeros(cypher_tab.shape, dtype=np.uint8)
        for i in range(plain_tab.shape[0]):
            plain_tab[i] = self.decode_chunk(cypher_tab[i])
        return plain_tab

    def __code_CBC(self, plain_tab: np.array, length: int) -> np.array:
        """
        Encode the plain_text using advanced_encryption_standard in Cipher Block Chain operation mode

        Args:
            plain_tab: array of text chunks
            length: number of chunks

        Returns:
            Table of encoded chunks
        """
        cypher_tab = np.zeros((length + 1, 16), dtype=np.uint8)
        cypher_tab[0] = np.random.randint(0, 2 ** 8 - 1, size=16, dtype=np.uint8)  # initialization_vector

        for i in range(length):
            plain_tab[i] ^= cypher_tab[i]
            cypher_tab[i + 1] = self.code_chunk(plain_tab[i])
        return cypher_tab

    def __decode_CBC(self, cypher_tab: np.array) -> np.array:
        """
        Decode the plain_text using advanced_encryption_standard in Cipher Block Chain operation mode

        Args:
            cypher_tab: array of text chunks

        Returns:
            Table of decoded chunks
        """
        length = cypher_tab.shape[0] - 1
        plain_tab = np.zeros((length, 16), dtype=np.uint8)

        for i in range(length):
            plain_tab[i] = self.decode_chunk(cypher_tab[i + 1])
            plain_tab[i] ^= cypher_tab[i]
        return plain_tab

    def __code_OFB(self, plain_tab: np.array, length: int) -> np.array:
        """
        Encode the plain_text using advanced_encryption_standard in Output feedback operation mode

        Args:
            plain_tab: array of text chunks
            length: number of chunks

        Returns:
            Table of encoded chunks
        """
        cypher_tab = np.zeros((length + 1, 16), dtype=np.uint8)
        initialization_vector = np.random.randint(0, 2 ** 8 - 1, size=16, dtype=np.uint8)
        cypher_tab[0] = initialization_vector

        for i in range(length):
            initialization_vector = self.code_chunk(initialization_vector)
            cypher_tab[i + 1] = initialization_vector ^ plain_tab[i]
        return cypher_tab

    def __decode_OFB(self, cypher_tab: np.array) -> np.array:
        """
        Decode the plain_text using advanced_encryption_standard in Output feedback operation mode

        Args:
            cypher_tab: array of text chunks

        Returns:
            Table of decoded chunks
        """
        length = cypher_tab.shape[0] - 1
        plain_tab = np.zeros((length, 16), dtype=np.uint8)
        initialization_vector = cypher_tab[0]

        for i in range(length):
            initialization_vector = self.code_chunk(initialization_vector)
            plain_tab[i] = initialization_vector ^ cypher_tab[i + 1]
        return plain_tab
