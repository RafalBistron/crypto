import numpy as np
from asymmetric.eliptic_curve import EllipticCurve
from typing import Tuple


class ObliviousTransfer(EllipticCurve):
    """
    Bellare-Micali Oblivious Transfer Construction.
    For simplicity of implementation I omit the Hash function on elliptic curve points, assuming semi honest setting

    Attributes:
        __messages: elements of cyclic subgroup simulating the messages to be sent in protocol
        __message_num: number of the message the party try to receive in protocol
        __key_ratio: difference between keys of receiver to be announced
        __my_exponents: private exponent used in protocol. If a party is a receiver, only one exponent is used
    """

    def __init__(self, a: int, b: int, p: int, messages: np.array = np.full(2, -1), message_num: int = 0,
                 find_generator: bool = True, g: np.array = np.full(2, np.nan), order: int = 0):
        """
        Initializes the ObliviousTransfer instance based on EllipticCurve

        Args:
            a,b: parameters of a curve
            p: prime modulo which calculations are preformed
            find_generator: flag, informing if a generator of a cyclic subgroup should be found or if it is given.
            If False, takes 'G' as a generator and 'order' as the order.
            g: generator of cyclic subgroup on elliptic curve
            order: order of a cyclic subgroup. If set to 0 while find_generator == False, it is corrected

            messages: two numbers, which encode the messages to share as exponents of generator G of cyclic subgroup
            message_num: number of the message the party try to receive in protocol
        """

        super(ObliviousTransfer, self).__init__(a, b, p, find_generator, g, order)

        self.__messages = np.zeros((2, 2), dtype=np.int64)
        if np.all(messages != -1):
            # if the party have messages to share, encode in as elements of cyclic subgroup
            self.__messages[0] = self._multiply(int(messages[0]), self.g)
            self.__messages[1] = self._multiply(int(messages[1]), self.g)
        self.__message_num = message_num
        try:
            # create ratio between, which public keys must satisfy
            exp = np.random.randint(2, self.order)
            self.key_ratio = self._multiply(exp, self.g)

            # generate private exponents
            self.__exponent_a = np.random.randint(2, self.order)
            self.__exponent_b = np.random.randint(2, self.order)

        except Exception as e:
            print("order of cyclic subgroup is too small")

    def get_subgroup_params(self) -> Tuple[np.array, int]:
        """
        Returns the parameters of a cyclic subgroup

        Returns:
            G: generator of a utilized cyclic subgroup
            order: order of a cyclic subgroup
        """
        return self.g.copy(), self.order

    def get_key_ratio(self) -> np.array:
        """
        Send required ratio, which key of the receiver must satisfy

        Returns:
            key ratio as an element of elliptic curve
        """
        return self.key_ratio

    def get_public_keys(self, key_ratio: np.array) -> np.array:
        """
        Send two public keys, satisfying key ratio.
        One of them, corresponding to the massage party wants to decode, is based on private exponent.

        Args:
            key_ratio: element of elliptic curve being the difference between two keys

        Returns:
            two public keys as elements of elliptic curve which satisfy the ratio
        """
        keys = np.zeros((2, 2), dtype=np.int64)
        keys[self.__message_num] = self._multiply(self.__exponent_a, self.g)
        keys[np.abs(1 - self.__message_num)] = self._subtract(key_ratio, keys[self.__message_num])
        return keys

    def send_messages(self, keys: np.array) -> np.array:
        """
        Check the ratio between the receiver (public) keys.
        If it's correct send two ciphertexts as in ElGamal protocol.
        Each of two generated ciphertext consists of two points on elliptic curve:
        generator raised to private exponent, and a sum of message to send with public key raised to the same private exponent.

        Args:
            public keys as elements of elliptic curve
        Returns:
            a pair of ciphertexts each being a pair of points from elliptic curve.
        """
        if np.all(self._add(keys[0], keys[1]) != self.key_ratio):
            print("Wrong key ratio. I don't trust you.")

        # two ciphertexts, each being a pair of eliptic curve points with two coordinates


        ciphertexts = np.zeros((2, 2, 2), dtype=np.int64)
        ciphertexts[0, 0] = self._multiply(self.__exponent_a, self.g)
        ciphertexts[0, 1] = self._add(self.__messages[0],
                                      self._multiply(self.__exponent_a, keys[0]))
        ciphertexts[1, 0] = self._multiply(self.__exponent_b, self.g)
        ciphertexts[1, 1] = self._add(self.__messages[1],
                                      self._multiply(self.__exponent_b, keys[1]))
        return ciphertexts

    def decrypt_messages(self, ciphertexts: np.array):
        """
        Decode the ciphertext corresponding to the message party tries to receive

        Args:
            ciphertexts:
        """
        chosen_ciphertext = ciphertexts[self.__message_num]
        self.__messages[self.__message_num] = self._subtract(chosen_ciphertext[1],
                                                             self._multiply(self.__exponent_a,
                                                                            chosen_ciphertext[0]))

    def change_key_ratio(self):
        """
        Randomly changes required key ratio
        """
        exp = np.random.randint(2, self.order)
        self.key_ratio = self._multiply(exp, self.g)

    def change_exponents(self):
        """
        Randomly changes two private exponents
        """
        try:
            self.__exponent_a = np.random.randint(2, self.order)
            self.__exponent_b = np.random.randint(2, self.order)
        except Exception as e:
            print("order of cyclic subgroup is too small")

    def get_message(self) -> np.array:
        """
        Get pair private messages. Should not be a public method, but it is to easily check the correctness.
        If the part is a receiver only one message can be obtained the other message is set to [0,0].

        Returns:
            Two points on elliptic curve corresponding to private message.
        """
        return self.__messages.copy()
