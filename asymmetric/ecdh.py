from typing import Tuple
import numpy as np
from asymmetric.eliptic_curve import EllipticCurve


class ECDH(EllipticCurve):
    """
    Class representing Elliptic Curve Diffie–Hellman key exchange protocol, based on  EllipticCurve

    Attributes:
        __my_exponent: private exponent used in protocol
        __secret: common secret to be obtained in protocol
    """

    def __init__(self, a, b, p, find_generator=True, g=np.full((2), np.nan), order=0):
        """
        Initialized ECDH instance based on EllipticCurve

        Args:
            a,b: parameters of a curve
            p: prime modulo which calculations are preformed
            find_generator: flag, informing if a generator of a cyclic subgroup should be found or if it is given.
            If False, takes 'G' as a generator and 'order' as the order.
            g: generator of cyclic subgroup on elliptic curve
            order: order of a cyclic subgroup. If set to 0 while find_generator == False, it is corrected
        """
        super().__init__(a, b, p, find_generator, g, order)
        self.__secret = np.nan, np.nan

        try:
            self.__my_exponent = np.random.randint(2, self.order)
        except Exception as e:
            raise ValueError("order of cyclic subgroup is too small")

    def get_subgroup_params(self) -> Tuple[np.array, int]:
        """
        Returns the parameters of a cyclic subgroup

        Returns:
            G: generator of a utilized cyclic subgroup
            order: order of a cyclic subgroup
        """
        return self.g.copy(), self.order

    def get_exp_gen(self) -> np.array:
        """
        Raise generator to private exponent

        Returns:
            generator of a cyclic subgroup raised to private exponent
        """
        return self._multiply(self.__my_exponent, self.g)


    def change_exponent(self):
        """
        Randomly change the private exponent
        """
        try:
            self.__my_exponent = np.random.randint(2, self.order)
        except Exception as e:
            print("order of cyclic subgroup is too small")

    def get_secret(self) -> np.array:
        """
        Get private secret. Should not be a public method, but it is to easily check the corectness
        """
        return self.__secret.copy()

    def set_secret(self, exp_gen: int):
        """
        Generate secret as 'exp_gen' raised to private exponent

        Args:
            exp_gen: element which should be raised to private exponent to obtain the common secret
        """
        self.__secret = self._multiply(self.__my_exponent, exp_gen)
        if np.any(np.isnan(self.__secret)):
            print("Please retry with different exponents")
