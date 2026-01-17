from typing import Tuple


class GaloisField:
    """
    Class representing operations in finite Galois field GF(2^8), or any other of the form 2^x, given the irreducible polynomial.
    Field elements are represented as integers via x = x_0 + x_1*2 + x_2* 2**2 + ...
    The private methods are used to implement operations on field elements as polynomials.
    (Yes, I know that the inverses cound be found in a simpler way than with Extended Euclidean algorithm, but that would be less fun)

    Attributes:
        degree: the degree of Galois field
        irreducible_polynomial: irreducible polynomial defining finite field encoded as integer x = x_0 + x_1*2 + x_2* 2**2 + ...
    """

    def __init__(self, degree: int = 8, irreducible_polynomial: int = 1 + 2 + 8 + 16 + 256):
        """
        Initializes the GaloisField instance with a degree of Galois field x and irreducible polynomial

       Args:
            degree: the degree of Galois field
            irreducible_polynomial: irreducible polynomial defining finite field encoded as integer x = x_0 + x_1*2 + x_2* 2**2 + ...
        """
        self.degree = degree
        self.irreducible_polynomial = irreducible_polynomial

        if irreducible_polynomial // (2 ** degree) == 0:
            print(
                "To small degree of irreducible polynomial! Prepare for wrong results for multiplication and inversion!")

    def add(self, p: int, q: int) -> int:
        """
        Adds two elements of Galois field, represented as integer x = x_0 + x_1*2 + x_2* 2**2 + ...

        Args:
            p,q: two elements, represented as integers
        Returns:
            sum of elements
        """
        return p ^ q


    def multiply(self, p: int, q: int) -> int:
        """
        Multiply two elements of Galois field, represented as integer x = x_0 + x_1*2 + x_2* 2**2 + ...

        Args:
            p,q: two elements of Galois Field, represented as integers
        Returns:
            result of multiplication in Galois Field
        """
        return self.__poly_div(self.__poly_multiply(p, q), self.irreducible_polynomial)[1]

    def inverse(self, p: int) -> int:
        """
        Get inverse of element p in Galois field using Extended Euclidean algorithm __extended_euclidean_algorithm.
        Because irreducible polynomial n_red have no divider
        p*x + y*n_red = 1
        for some x,y. Thus, modulo irreducible polynomial, we get an inverse
        p*x = 1

        Args:
            p: an element to invert, represented as an integer p = p_0 + p_1*2 + p_2* 2**2 + ...

        Returns:
            Inverse in Galois Field
        """

        if p == 0:
            return p  # just a convention to make inverse function a bijection
        return self.__extended_euclidean_algorithm(self.irreducible_polynomial, p)[1]


    def __extended_euclidean_algorithm(self, r0: int, r1: int) -> Tuple[int, int, int]:
        """
        Applies Extended Euclidean algorithm for two two polynomials modulo 2, represented as integer x = x_0 + x_1*2 + x_2* 2**2 + ...

        Args:
            r0,r1: two elements of Galois Field, represented as integers satisfying r0 > r1
        Returns:
            x,y: two elements of Galois Field such that x*r0 + y+r1 = GCD(r0,r1)
            r0: greatest common denominator (GCD) of inputs r0, r1
        """
        x = 1
        y = 0
        r = 0
        s = 1

        while r1 != 0:
            q, c = self.__poly_div(r0, r1)
            r0 = r1
            r1 = c

            tmp_r = r
            tmp_s = s
            r = self.add(x, self.multiply(q, r))
            s = self.add(y, self.multiply(q, s))
            x = tmp_r
            y = tmp_s

        return x, y, r0

    def __poly_multiply(self, p: int, q: int) -> int:
        """
        Multiply two polynomials modulo 2, represented as integers x = x_0 + x_1*2 + x_2* 2**2 + ...

        Args:
            p,q: two polynomials, represented as integers
        Returns:
            product of the polynomials
        """
        answer = 0
        i = 0
        while q != 0:
            q_i = q % 2
            answer = self.add(answer, (p * q_i) * (2 ** i))
            i += 1
            q = q // 2
        return answer

    def __poly_degree(self, p: int) -> int:
        """Returns a degree of a polynomial over GF(2): number of digits in representation x = x_0 + x_1*2 + x_2* 2**2 + ...

        Args:
            p: polynomial represented as integer
        Returns:
            degree of the polynomial
        """
        if p == 0:
            return 0
        i = -1
        while p != 0:
            i += 1
            p = p // 2
        return i

    def __poly_div(self, p: int, q: int) -> Tuple[int, int]:
        """
        Divide two polynomials modulo 2, represented as integer x = x_0 + x_1*2 + x_2* 2**2 + ...

        Args:
            p,q: two polynomials, represented as integers
        Returns:
            result: result of division
            rest: rest from division
        """
        if q == 0:
            print("DO NOT DIVIDE BY 0!")
            return 0, 0
        rest = p
        result = 0
        p_size = self.__poly_degree(p) + 1
        q_size = self.__poly_degree(q) + 1
        for i in range(p_size - q_size + 1)[::-1]:
            if (rest // (2 ** (q_size - 1 + i))) % 2 == 1:
                result = result * 2 + 1
                rest = self.add(rest, q * (2 ** i))
            else:
                result = result * 2
        return result, rest
