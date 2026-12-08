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


parsed_code = "( self._arg_cpl0 + ( self._arg_cpl1 + self._arg_cpl2 * sin ( self._cte_cpl0 * pi * t / self._arg_cpl3 ) + self._arg_cpl4 * cos ( self._cte_cpl1 * pi * t / self._arg_cpl3 ) + self._arg_cpl5 * sin ( self._cte_cpl2 * pi * t / self._arg_cpl3 ) + self._arg_cpl6 * cos ( self._cte_cpl3 * pi * t / self._arg_cpl3 ) + self._arg_cpl7 * sin ( self._cte_cpl4 * pi * t / self._arg_cpl3 ) + self._arg_cpl8 * cos ( self._cte_cpl5 * pi * t / self._arg_cpl3 ) + self._arg_cpl9 * sin ( self._cte_cpl6 * pi * t / self._arg_cpl3 ) + self._arg_cpl10 * cos ( self._cte_cpl7 * pi * t / self._arg_cpl3 ) + self._arg_cpl11 * sin ( self._cte_cpl8 * pi * t / self._arg_cpl3 ) + self._arg_cpl12 * cos ( self._cte_cpl9 * pi * t / self._arg_cpl3 ) + self._arg_cpl13 * sin ( self._cte_cpl10 * pi * t / self._arg_cpl3 ) + self._arg_cpl14 * cos ( self._cte_cpl11 * pi * t / self._arg_cpl3 ) + self._arg_cpl15 * sin ( self._cte_cpl12 * pi * t / self._arg_cpl3 ) + self._arg_cpl16 * cos ( self._cte_cpl13 * pi * t / self._arg_cpl3 ) + self._arg_cpl17 * sin ( self._cte_cpl14 * pi * t / self._arg_cpl3 ) + self._arg_cpl18 * cos ( self._cte_cpl15 * pi * t / self._arg_cpl3 ) + self._arg_cpl19 * sin ( self._cte_cpl16 * pi * t / self._arg_cpl3 ) + self._arg_cpl20 * cos ( self._cte_cpl17 * pi * t / self._arg_cpl3 ) + self._arg_cpl21 * sin ( self._cte_cpl18 * pi * t / self._arg_cpl3 ))) * sin ( self._arg_cpl22 * t )"

@cython.auto_pickle(True)
cdef class StrCoefficient(Coefficient):
    """
    String compiled as a :obj:`.Coefficient` using cython.
    """
    cdef:
        str codeString
        complex _cte_cpl0
        complex _cte_cpl1
        complex _cte_cpl2
        complex _cte_cpl3
        complex _cte_cpl4
        complex _cte_cpl5
        complex _cte_cpl6
        complex _cte_cpl7
        complex _cte_cpl8
        complex _cte_cpl9
        complex _cte_cpl10
        complex _cte_cpl11
        complex _cte_cpl12
        complex _cte_cpl13
        complex _cte_cpl14
        complex _cte_cpl15
        complex _cte_cpl16
        complex _cte_cpl17
        complex _cte_cpl18
        str key0
        complex _arg_cpl0
        str key1
        complex _arg_cpl1
        str key2
        complex _arg_cpl2
        str key3
        complex _arg_cpl3
        str key4
        complex _arg_cpl4
        str key5
        complex _arg_cpl5
        str key6
        complex _arg_cpl6
        str key7
        complex _arg_cpl7
        str key8
        complex _arg_cpl8
        str key9
        complex _arg_cpl9
        str key10
        complex _arg_cpl10
        str key11
        complex _arg_cpl11
        str key12
        complex _arg_cpl12
        str key13
        complex _arg_cpl13
        str key14
        complex _arg_cpl14
        str key15
        complex _arg_cpl15
        str key16
        complex _arg_cpl16
        str key17
        complex _arg_cpl17
        str key18
        complex _arg_cpl18
        str key19
        complex _arg_cpl19
        str key20
        complex _arg_cpl20
        str key21
        complex _arg_cpl21
        str key22
        complex _arg_cpl22


    def __init__(self, base, var, cte, args):
        self.codeString = base
        self._cte_cpl0 = cte[0]
        self._cte_cpl1 = cte[1]
        self._cte_cpl2 = cte[2]
        self._cte_cpl3 = cte[3]
        self._cte_cpl4 = cte[4]
        self._cte_cpl5 = cte[5]
        self._cte_cpl6 = cte[6]
        self._cte_cpl7 = cte[7]
        self._cte_cpl8 = cte[8]
        self._cte_cpl9 = cte[9]
        self._cte_cpl10 = cte[10]
        self._cte_cpl11 = cte[11]
        self._cte_cpl12 = cte[12]
        self._cte_cpl13 = cte[13]
        self._cte_cpl14 = cte[14]
        self._cte_cpl15 = cte[15]
        self._cte_cpl16 = cte[16]
        self._cte_cpl17 = cte[17]
        self._cte_cpl18 = cte[18]
        self.key0 = var[0]
        self.key1 = var[1]
        self.key2 = var[2]
        self.key3 = var[3]
        self.key4 = var[4]
        self.key5 = var[5]
        self.key6 = var[6]
        self.key7 = var[7]
        self.key8 = var[8]
        self.key9 = var[9]
        self.key10 = var[10]
        self.key11 = var[11]
        self.key12 = var[12]
        self.key13 = var[13]
        self.key14 = var[14]
        self.key15 = var[15]
        self.key16 = var[16]
        self.key17 = var[17]
        self.key18 = var[18]
        self.key19 = var[19]
        self.key20 = var[20]
        self.key21 = var[21]
        self.key22 = var[22]
        self._arg_cpl0 = args[self.key0]
        self._arg_cpl1 = args[self.key1]
        self._arg_cpl2 = args[self.key2]
        self._arg_cpl3 = args[self.key3]
        self._arg_cpl4 = args[self.key4]
        self._arg_cpl5 = args[self.key5]
        self._arg_cpl6 = args[self.key6]
        self._arg_cpl7 = args[self.key7]
        self._arg_cpl8 = args[self.key8]
        self._arg_cpl9 = args[self.key9]
        self._arg_cpl10 = args[self.key10]
        self._arg_cpl11 = args[self.key11]
        self._arg_cpl12 = args[self.key12]
        self._arg_cpl13 = args[self.key13]
        self._arg_cpl14 = args[self.key14]
        self._arg_cpl15 = args[self.key15]
        self._arg_cpl16 = args[self.key16]
        self._arg_cpl17 = args[self.key17]
        self._arg_cpl18 = args[self.key18]
        self._arg_cpl19 = args[self.key19]
        self._arg_cpl20 = args[self.key20]
        self._arg_cpl21 = args[self.key21]
        self._arg_cpl22 = args[self.key22]


    cpdef Coefficient copy(self):
        """Return a copy of the :obj:`.Coefficient`."""
        cdef StrCoefficient out = StrCoefficient.__new__(StrCoefficient)
        out.codeString = self.codeString
        out._cte_cpl0 = self._cte_cpl0
        out._cte_cpl1 = self._cte_cpl1
        out._cte_cpl2 = self._cte_cpl2
        out._cte_cpl3 = self._cte_cpl3
        out._cte_cpl4 = self._cte_cpl4
        out._cte_cpl5 = self._cte_cpl5
        out._cte_cpl6 = self._cte_cpl6
        out._cte_cpl7 = self._cte_cpl7
        out._cte_cpl8 = self._cte_cpl8
        out._cte_cpl9 = self._cte_cpl9
        out._cte_cpl10 = self._cte_cpl10
        out._cte_cpl11 = self._cte_cpl11
        out._cte_cpl12 = self._cte_cpl12
        out._cte_cpl13 = self._cte_cpl13
        out._cte_cpl14 = self._cte_cpl14
        out._cte_cpl15 = self._cte_cpl15
        out._cte_cpl16 = self._cte_cpl16
        out._cte_cpl17 = self._cte_cpl17
        out._cte_cpl18 = self._cte_cpl18
        out.key0 = self.key0
        out._arg_cpl0 = self._arg_cpl0
        out.key1 = self.key1
        out._arg_cpl1 = self._arg_cpl1
        out.key2 = self.key2
        out._arg_cpl2 = self._arg_cpl2
        out.key3 = self.key3
        out._arg_cpl3 = self._arg_cpl3
        out.key4 = self.key4
        out._arg_cpl4 = self._arg_cpl4
        out.key5 = self.key5
        out._arg_cpl5 = self._arg_cpl5
        out.key6 = self.key6
        out._arg_cpl6 = self._arg_cpl6
        out.key7 = self.key7
        out._arg_cpl7 = self._arg_cpl7
        out.key8 = self.key8
        out._arg_cpl8 = self._arg_cpl8
        out.key9 = self.key9
        out._arg_cpl9 = self._arg_cpl9
        out.key10 = self.key10
        out._arg_cpl10 = self._arg_cpl10
        out.key11 = self.key11
        out._arg_cpl11 = self._arg_cpl11
        out.key12 = self.key12
        out._arg_cpl12 = self._arg_cpl12
        out.key13 = self.key13
        out._arg_cpl13 = self._arg_cpl13
        out.key14 = self.key14
        out._arg_cpl14 = self._arg_cpl14
        out.key15 = self.key15
        out._arg_cpl15 = self._arg_cpl15
        out.key16 = self.key16
        out._arg_cpl16 = self._arg_cpl16
        out.key17 = self.key17
        out._arg_cpl17 = self._arg_cpl17
        out.key18 = self.key18
        out._arg_cpl18 = self._arg_cpl18
        out.key19 = self.key19
        out._arg_cpl19 = self._arg_cpl19
        out.key20 = self.key20
        out._arg_cpl20 = self._arg_cpl20
        out.key21 = self.key21
        out._arg_cpl21 = self._arg_cpl21
        out.key22 = self.key22
        out._arg_cpl22 = self._arg_cpl22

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
            if self.key1 in kwargs:
                out._arg_cpl1 = kwargs[self.key1]
            if self.key2 in kwargs:
                out._arg_cpl2 = kwargs[self.key2]
            if self.key3 in kwargs:
                out._arg_cpl3 = kwargs[self.key3]
            if self.key4 in kwargs:
                out._arg_cpl4 = kwargs[self.key4]
            if self.key5 in kwargs:
                out._arg_cpl5 = kwargs[self.key5]
            if self.key6 in kwargs:
                out._arg_cpl6 = kwargs[self.key6]
            if self.key7 in kwargs:
                out._arg_cpl7 = kwargs[self.key7]
            if self.key8 in kwargs:
                out._arg_cpl8 = kwargs[self.key8]
            if self.key9 in kwargs:
                out._arg_cpl9 = kwargs[self.key9]
            if self.key10 in kwargs:
                out._arg_cpl10 = kwargs[self.key10]
            if self.key11 in kwargs:
                out._arg_cpl11 = kwargs[self.key11]
            if self.key12 in kwargs:
                out._arg_cpl12 = kwargs[self.key12]
            if self.key13 in kwargs:
                out._arg_cpl13 = kwargs[self.key13]
            if self.key14 in kwargs:
                out._arg_cpl14 = kwargs[self.key14]
            if self.key15 in kwargs:
                out._arg_cpl15 = kwargs[self.key15]
            if self.key16 in kwargs:
                out._arg_cpl16 = kwargs[self.key16]
            if self.key17 in kwargs:
                out._arg_cpl17 = kwargs[self.key17]
            if self.key18 in kwargs:
                out._arg_cpl18 = kwargs[self.key18]
            if self.key19 in kwargs:
                out._arg_cpl19 = kwargs[self.key19]
            if self.key20 in kwargs:
                out._arg_cpl20 = kwargs[self.key20]
            if self.key21 in kwargs:
                out._arg_cpl21 = kwargs[self.key21]
            if self.key22 in kwargs:
                out._arg_cpl22 = kwargs[self.key22]

            return out
        return self

    @cython.initializedcheck(False)
    @cython.cdivision(True)
    cdef complex _call(self, double t) except *:
        return ( self._arg_cpl0 + ( self._arg_cpl1 + self._arg_cpl2 * sin ( self._cte_cpl0 * pi * t / self._arg_cpl3 ) + self._arg_cpl4 * cos ( self._cte_cpl1 * pi * t / self._arg_cpl3 ) + self._arg_cpl5 * sin ( self._cte_cpl2 * pi * t / self._arg_cpl3 ) + self._arg_cpl6 * cos ( self._cte_cpl3 * pi * t / self._arg_cpl3 ) + self._arg_cpl7 * sin ( self._cte_cpl4 * pi * t / self._arg_cpl3 ) + self._arg_cpl8 * cos ( self._cte_cpl5 * pi * t / self._arg_cpl3 ) + self._arg_cpl9 * sin ( self._cte_cpl6 * pi * t / self._arg_cpl3 ) + self._arg_cpl10 * cos ( self._cte_cpl7 * pi * t / self._arg_cpl3 ) + self._arg_cpl11 * sin ( self._cte_cpl8 * pi * t / self._arg_cpl3 ) + self._arg_cpl12 * cos ( self._cte_cpl9 * pi * t / self._arg_cpl3 ) + self._arg_cpl13 * sin ( self._cte_cpl10 * pi * t / self._arg_cpl3 ) + self._arg_cpl14 * cos ( self._cte_cpl11 * pi * t / self._arg_cpl3 ) + self._arg_cpl15 * sin ( self._cte_cpl12 * pi * t / self._arg_cpl3 ) + self._arg_cpl16 * cos ( self._cte_cpl13 * pi * t / self._arg_cpl3 ) + self._arg_cpl17 * sin ( self._cte_cpl14 * pi * t / self._arg_cpl3 ) + self._arg_cpl18 * cos ( self._cte_cpl15 * pi * t / self._arg_cpl3 ) + self._arg_cpl19 * sin ( self._cte_cpl16 * pi * t / self._arg_cpl3 ) + self._arg_cpl20 * cos ( self._cte_cpl17 * pi * t / self._arg_cpl3 ) + self._arg_cpl21 * sin ( self._cte_cpl18 * pi * t / self._arg_cpl3 ))) * sin ( self._arg_cpl22 * t )

    def __eq__(self, other):
        if self is other:
            return True

        if type(self) is not type(other):
            return False
        # cast other to StrCoefficient to access cdef attributes
        cdef StrCoefficient c_other = other
        return all([
            c_other._cte_cpl0 == self._cte_cpl0,
            c_other._cte_cpl1 == self._cte_cpl1,
            c_other._cte_cpl2 == self._cte_cpl2,
            c_other._cte_cpl3 == self._cte_cpl3,
            c_other._cte_cpl4 == self._cte_cpl4,
            c_other._cte_cpl5 == self._cte_cpl5,
            c_other._cte_cpl6 == self._cte_cpl6,
            c_other._cte_cpl7 == self._cte_cpl7,
            c_other._cte_cpl8 == self._cte_cpl8,
            c_other._cte_cpl9 == self._cte_cpl9,
            c_other._cte_cpl10 == self._cte_cpl10,
            c_other._cte_cpl11 == self._cte_cpl11,
            c_other._cte_cpl12 == self._cte_cpl12,
            c_other._cte_cpl13 == self._cte_cpl13,
            c_other._cte_cpl14 == self._cte_cpl14,
            c_other._cte_cpl15 == self._cte_cpl15,
            c_other._cte_cpl16 == self._cte_cpl16,
            c_other._cte_cpl17 == self._cte_cpl17,
            c_other._cte_cpl18 == self._cte_cpl18,
            c_other.key0 == self.key0,
            c_other._arg_cpl0 == self._arg_cpl0,
            c_other.key1 == self.key1,
            c_other._arg_cpl1 == self._arg_cpl1,
            c_other.key2 == self.key2,
            c_other._arg_cpl2 == self._arg_cpl2,
            c_other.key3 == self.key3,
            c_other._arg_cpl3 == self._arg_cpl3,
            c_other.key4 == self.key4,
            c_other._arg_cpl4 == self._arg_cpl4,
            c_other.key5 == self.key5,
            c_other._arg_cpl5 == self._arg_cpl5,
            c_other.key6 == self.key6,
            c_other._arg_cpl6 == self._arg_cpl6,
            c_other.key7 == self.key7,
            c_other._arg_cpl7 == self._arg_cpl7,
            c_other.key8 == self.key8,
            c_other._arg_cpl8 == self._arg_cpl8,
            c_other.key9 == self.key9,
            c_other._arg_cpl9 == self._arg_cpl9,
            c_other.key10 == self.key10,
            c_other._arg_cpl10 == self._arg_cpl10,
            c_other.key11 == self.key11,
            c_other._arg_cpl11 == self._arg_cpl11,
            c_other.key12 == self.key12,
            c_other._arg_cpl12 == self._arg_cpl12,
            c_other.key13 == self.key13,
            c_other._arg_cpl13 == self._arg_cpl13,
            c_other.key14 == self.key14,
            c_other._arg_cpl14 == self._arg_cpl14,
            c_other.key15 == self.key15,
            c_other._arg_cpl15 == self._arg_cpl15,
            c_other.key16 == self.key16,
            c_other._arg_cpl16 == self._arg_cpl16,
            c_other.key17 == self.key17,
            c_other._arg_cpl17 == self._arg_cpl17,
            c_other.key18 == self.key18,
            c_other._arg_cpl18 == self._arg_cpl18,
            c_other.key19 == self.key19,
            c_other._arg_cpl19 == self._arg_cpl19,
            c_other.key20 == self.key20,
            c_other._arg_cpl20 == self._arg_cpl20,
            c_other.key21 == self.key21,
            c_other._arg_cpl21 == self._arg_cpl21,
            c_other.key22 == self.key22,
            c_other._arg_cpl22 == self._arg_cpl22,
        ])

