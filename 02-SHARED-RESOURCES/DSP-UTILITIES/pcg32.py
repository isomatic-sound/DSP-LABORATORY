"""Reference PCG-XSH-RR 64/32 generator with PCG's 64-bit LCG state."""

MASK32 = (1 << 32) - 1
MASK64 = (1 << 64) - 1
MULTIPLIER = 6364136223846793005
STREAM = 54


class PCG32:
    """PCG32 XSH-RR stream, matching the reference initialization procedure.

    `seed` is the initial state; `stream` selects the sequence. All state
    operations wrap modulo 2**64 and outputs wrap modulo 2**32.
    """

    def __init__(self, seed: int, stream: int = STREAM) -> None:
        if not 0 <= seed <= MASK64:
            raise ValueError("seed must fit in an unsigned 64-bit integer")
        if not 0 <= stream <= (MASK64 >> 1):
            raise ValueError("stream must fit in 63 bits")
        self.state = 0
        self.increment = ((stream << 1) | 1) & MASK64
        self.next_uint32()
        self.state = (self.state + seed) & MASK64
        self.next_uint32()

    def next_uint32(self) -> int:
        """Return one 32-bit PCG-XSH-RR value and advance the internal state."""
        oldstate = self.state
        self.state = (oldstate * MULTIPLIER + self.increment) & MASK64
        xorshifted = (((oldstate >> 18) ^ oldstate) >> 27) & MASK32
        rotation = oldstate >> 59
        return ((xorshifted >> rotation) | (xorshifted << ((-rotation) & 31))) & MASK32

    def bounded_uint(self, bound: int) -> int:
        """Return an unbiased integer in [0, bound) using rejection sampling.

        `threshold = 2**32 mod bound` is the size of the low incomplete bucket.
        Values below it are rejected; accepted values are reduced modulo bound.
        """
        if not 1 <= bound <= (1 << 32):
            raise ValueError("bound must be in [1, 2**32]")
        threshold = (1 << 32) % bound
        while True:
            value = self.next_uint32()
            if value >= threshold:
                return value % bound
