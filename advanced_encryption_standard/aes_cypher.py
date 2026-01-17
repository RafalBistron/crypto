from typing import Union
import numpy as np
from advanced_encryption_standard.galois_field import GaloisField


class AESCypher:
    """ 
    Class representing Advanced Encryption Standard code, designed to work on table of uint8.
    Public methods 'code_chunk' and 'decode_chunk' are designed to code and decode 128 bits of message in a form of uint8 array.

    Attributes:
        galois:   instance of GF_2_x representing Galois field 2**8
        __key:    key used in advanced_encryption_standard encryption, represented as bitstring or numpy array of 16 np.uint8
        __subkey: 11 subkeys used in advanced_encryption_standard encryption, each represented as 4x4 matrix of np.unit generated in __key_expansion()
        SBox:     SBox encoding composition of inverse in galois field and affine transformation. Generated in __substitute() and used in __sub()
        SBox_inv: SBox encoding inverse of SBox transformation. Generated in __init__() and used in __sub()
        A_mix:    matrix used in column mixing, implemented as Galois matrix multiplication. Generated in __init__() and used in __mix_columns()
        A_unmix:  inverse of  A_mix used to invert column mixing. Generated in __init__() and used in __mix_columns()

    """

    def __init__(self, key: Union[np.array, str]):
        """
        Initializes the AES_cypher instance with a key

        Args:
            key: key used in advanced_encryption_standard encryption, represented as bitstring or numpy array of 16 np.uint8
        """
        self.galois = GaloisField(degree= 8)

        # prepare SBox blocks
        self.SBox = np.zeros((16,16),dtype = np.uint8)
        self.SBox_inv = np.zeros((16,16),dtype = np.uint8)
        for i in range(16):
            for j in range(16):
                sub = self.__substitute(i*16 +j)
                self.SBox[i,j] = sub
                self.SBox_inv[sub//16,sub%16] = i*16 +j


        # matrices used in function mix_columns
        # does not have np.unit8 type on purpose to not encounter overflow in galois multiplication
        self.A_mix = np.array([[2,3,1,1],
                               [1,2,3,1],
                               [1,1,2,3],
                               [3,1,1,2]])
        self.A_unmix = np.array([[14, 11, 13, 9],
                                 [ 9, 14, 11, 13],
                                 [13,  9, 14, 11],
                                 [11, 13,  9, 14]])

        # prepare key and subkeys
        if isinstance(key, str): #in case of key as a bitstring
            key_tab = np.zeros(16,dtype =  np.uint8)
            for i in range(16):
                key_tab[i] = int(key[i:i+8],2)
            key = key_tab
        self.__key = key.astype(np.uint8)
        self.__subkeys = self.__key_expansion(key.astype(np.uint8))

    def __substitute(self,p: int) -> int:
        """
        Prepare elements of SBox by applying nonlinear transformation SubBytes on input.
        For efficiency the results of operation are stored in self.SBox and self.SBox_inv

        Args:
            p: input of nonlinear map

        Returns:
            Affine transformation of Galois inverse of p
        """
        A = np.array([[1, 1, 1, 1, 1, 0, 0, 0],
                      [0, 1, 1, 1, 1, 1, 0, 0],
                      [0, 0, 1, 1, 1, 1, 1, 0],
                      [0, 0, 0, 1, 1, 1, 1, 1],
                      [1, 0, 0, 0, 1, 1, 1, 1],
                      [1, 1, 0, 0, 0, 1, 1, 1],
                      [1, 1, 1, 0, 0, 0, 1, 1],
                      [1, 1, 1, 1, 0, 0, 0, 1]])
        v = 64 + 32 + 2 + 1  #[0, 1, 1, 0, 0, 0, 1, 1]

        # invert the input and decompose it as a vector over Galois Field GF(2)
        p_inv = self.galois.inverse(p)
        p_inv_array = np.zeros(8)
        for i in range(8):
            p_inv_array[7-i] = p_inv%2
            p_inv = p_inv//2

        mul_res = np.dot(A,p_inv_array)%2
        # change representation back into element of GF(2**8) and add to element v
        res = 0
        for i in range(8):
            res += int(mul_res[i])
            res = res*2
        res =  res//2      
        return res^v #galois addition simplifies to xor

    
    @staticmethod
    def __to_block(chunk: np.array) -> np.array:
        """
        Reshape a chunk on 128 bytes into 4x4 table of GF(2^8) elements

        Args:
            chunk: numpy array of 16 integers

        Returns:
            reshaped array with type np.uint8
        """
        return chunk.reshape((4,4)).astype(np.uint8)

    @staticmethod
    def __to_chunk(block: np.array) -> np.array:
        """
        Reshape 4x4 table of GF(2^8) elements into one dimensional array

        Args:
            block: numpy array of integers with shape (4,4)

        Returns:
            reshaped array with type np.uint8
        """
        return block.reshape(-1).astype(np.uint8)
    
    def __key_expansion(self,key: np.array) -> np.array:
        """
        Generate 11 subkeys from a given key

        Args:
            key: numpy array of 16 elements with type np.unit

        Returns:
            numpy array of 11 subkeys, each represented as 4x4 matrix of np.unit
        """
        rci = np.array([1, 2, 4, 8, 16, 32, 64, 128, 27, 54],dtype = np.uint8)
        
        keys_tab = np.zeros((11,4,4),dtype = np.uint8)
        keys_tab[0] = self.__to_block(key)

        for i in range(10):
            tmp = np.zeros(4,dtype = np.uint8)
            for a in range(4):
                ind_pair = keys_tab[i][3][(a+1)%4] #shitf
                tmp[a] = self.SBox[ind_pair // 16][ind_pair % 16] #mix
                if a == 0:
                    tmp[a] ^= rci[i] #galois addition simplifies to xor
                tmp[a] ^= keys_tab[i,0,a] #galois addition simplifies to xor
            keys_tab[i+1,0] = tmp

            for j in range(3):
                for a in range(4):
                    keys_tab[i+1,j+1,a] =  keys_tab[i+1,j,a]^keys_tab[i,j+1,a]
        return keys_tab


    ## Methods to code/decode one block

    def __shift_rows(self, block: np.array, inverse: bool = False) -> np.array:
        """
        Shift rows of 4x4 table of GF(2^8) elements

        Args:
            block: numpy array of integers with shape (4,4)
            inverse: flag denoting in which direction rows should be shifted

        Returns:
            reshaped array with type np.uint8
        """
        r, c = np.ogrid[:block.shape[0], : block.shape[1]]
        if not inverse: 
            return block[r,(r+c)%4]
        else:
            return block[r,(-r+c)%4]           

    def __mix_columns(self, block: np.array,  inverse: bool = False) -> np.array:
        """
        Mix columns of 4x4 table of GF(2^8) elements, by matrix multiplication with constant matrix A

        Args:
            block: numpy array of integers with shape (4,4)
            inverse: flag denoting of the operation should be inverted

        Returns:
            Array with mixed columns
        """
        if not inverse:
            A = self.A_mix
        else:
            A = self.A_unmix
        new_block = np.zeros((4,4),dtype =  np.uint8)
        for i in range(4):
            for j in range(4):
                for k in range(4):
                    new_block[i,j] ^= self.galois.multiply(A[i,k], block[k,j]) #galois addition simplifies to xor
        return new_block

    def __sub(self, block: np.array, inverse: bool= False) -> np.array:
        """
        Apply SBox on elements on 'block' elements

        Args:
            block: numpy array of integers with shape (4,4)
            inverse: flag denoting of the operation should be inverted

        Returns:
            Array with mixed columns
        """
        new_block = np.zeros((4,4),dtype = np.uint8)
        for i in range(4):
            for j in range(4):
                if not inverse:
                    new_block[i,j] = self.SBox[block[i,j]//16,block[i,j]%16]
                else: 
                    new_block[i,j] = self.SBox_inv[block[i,j]//16,block[i,j]%16]
        return new_block

    def code_chunk(self,chunk: np.array) -> np.array:
        """
        Encodes a chunk of 128 bits.

        Args:
            chunk: numpy array of 16 elements with type np.unit8

        Returns:
            Encoded chunk
        """
        block = self.__to_block(chunk)

        block ^= self.__subkeys[0] #galois addition simplifies to xor
        for i in range(9):
            block = self.__sub(block)
            block = self.__shift_rows(block)
            block = self.__mix_columns(block)
            block ^= self.__subkeys[i+1] #galois addition simplifies to xor
        block = self.__sub(block)
        block = self.__shift_rows(block)
        block ^= self.__subkeys[10] #galois addition simplifies to xor
        
        return self.__to_chunk(block)

    def decode_chunk(self, chunk):
        """
        Decodes a chunk of 128 bits.

        Args:
            chunk: numpy array of 16 elements with type np.unit8

        Returns:
            Decoded chunk
        """
        block = self.__to_block(chunk)

        block ^= self.__subkeys[10] #galois addition simplifies to xor
        block = self.__shift_rows(block,inverse = True)
        block = self.__sub(block,inverse = True)
        for i in range(9)[::-1]:
            block ^= self.__subkeys[i+1] #galois addition simplifies to xor
            block = self.__mix_columns(block,inverse = True)
            block = self.__shift_rows(block,inverse = True)
            block = self.__sub(block,inverse = True)
        block ^= self.__subkeys[0]   #galois addition simplifies to xor

        return self.__to_chunk(block)
