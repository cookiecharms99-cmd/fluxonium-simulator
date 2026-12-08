#cython: language_level=3
# This file is generated automatically by QuTiP.

import numpy as np
import scipy.special as spe
from scipy.special cimport cython_special
cimport cython
from qutip.core.cy.coefficient cimport Coefficient
from qutip.core.cy.math cimport erf, zerf
from qutip.core.cy.complex_math cimport *
from qutip.core.data cimport Data
cdef double pi = 3.14159265358979323


parsed_code = "self._arg_cpl0 * sin ( t )"

@cython.auto_pickle(True)
cdef class StrCoefficient(Coefficient):
    """
    String compiled as a :obj:`.Coefficient` using cython.
    """
    cdef:
        str codeString
        str key0
        complex _arg_cpl0


    def __init__(self, base, var, cte, args):
        self.codeString = base
        self.key0 = var[0]
        self._arg_cpl0 = args[self.key0]


    cpdef Coefficient copy(self):
        """Return a copy of the :obj:`.Coefficient`."""
        cdef StrCoefficient out = StrCoefficient.__new__(StrCoefficient)
        out.codeString = self.codeString
        out.key0 = self.key0
        out._arg_cpl0 = self._arg_cpl0

        return out

    def replace_arguments(self, _args=None, **kwargs):
        """
        Return a :obj:`.Coefficient` with args changed for :obj:`.Coefficient`
        built from 'str' or a python function. Or a the :obj:`.Coefficient`
        itself if the :obj:`.Coefficient` does not use arguments. New arguments
        can be passed as a dict or as keywords.

        Parameters
        ----------
        _args : dict
            Dictionary of arguments to replace.

        **kwargs
            Arguments to replace.
        """
        cdef StrCoefficient out

        if _args:
            kwargs.update(_args)
        if kwargs:
            out = self.copy()
            if self.key0 in kwargs:
                out._arg_cpl0 = kwargs[self.key0]

            return out
        return self

    @cython.initializedcheck(False)
    @cython.cdivision(True)
    cdef complex _call(self, double t) except *:
        return self._arg_cpl0 * sin ( t )

    def __eq__(self, other):
        if self is other:
            return True

        if type(self) is not type(other):
            return False
        # cast other to StrCoefficient to access cdef attributes
        cdef StrCoefficient c_other = other
        return all([
            c_other.key0 == self.key0,
            c_other._arg_cpl0 == self._arg_cpl0,
        ])

