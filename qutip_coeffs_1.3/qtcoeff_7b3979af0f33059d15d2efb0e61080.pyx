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


parsed_code = "cos ( self._arg_cpl0 + ( self._arg_cpl1 * sin ( self._cte_cpl0 * pi * t / self._arg_cpl2 ) + self._arg_cpl3 * sin ( self._cte_cpl1 * pi * t / self._arg_cpl2 ) + self._arg_cpl4 * sin ( self._cte_cpl2 * pi * t / self._arg_cpl2 ) + self._arg_cpl5 * sin ( self._cte_cpl3 * pi * t / self._arg_cpl2 ) + self._arg_cpl6 * sin ( self._cte_cpl4 * pi * t / self._arg_cpl2 ) + self._arg_cpl7 * sin ( self._cte_cpl5 * pi * t / self._arg_cpl2 ) + self._arg_cpl8 * sin ( self._cte_cpl6 * pi * t / self._arg_cpl2 ) + self._arg_cpl9 * sin ( self._cte_cpl7 * pi * t / self._arg_cpl2 ) + self._arg_cpl10 * sin ( self._cte_cpl8 * pi * t / self._arg_cpl2 ) + self._arg_cpl11 * sin ( self._cte_cpl9 * pi * t / self._arg_cpl2 ) + self._arg_cpl12 * sin ( self._cte_cpl10 * pi * t / self._arg_cpl2 ) + self._arg_cpl13 * sin ( self._cte_cpl11 * pi * t / self._arg_cpl2 ) + self._arg_cpl14 * sin ( self._cte_cpl12 * pi * t / self._arg_cpl2 ) + self._arg_cpl15 * sin ( self._cte_cpl13 * pi * t / self._arg_cpl2 ) + self._arg_cpl16 * sin ( self._cte_cpl14 * pi * t / self._arg_cpl2 ) + self._arg_cpl17 * sin ( self._cte_cpl15 * pi * t / self._arg_cpl2 ) + self._arg_cpl18 * sin ( self._cte_cpl16 * pi * t / self._arg_cpl2 ) + self._arg_cpl19 * sin ( self._cte_cpl17 * pi * t / self._arg_cpl2 ) + self._arg_cpl20 * sin ( self._cte_cpl18 * pi * t / self._arg_cpl2 ) + self._arg_cpl21 * sin ( self._cte_cpl19 * pi * t / self._arg_cpl2 ) + self._arg_cpl22 * sin ( self._cte_cpl20 * pi * t / self._arg_cpl2 ) + self._arg_cpl23 * sin ( self._cte_cpl21 * pi * t / self._arg_cpl2 ) + self._arg_cpl24 * sin ( self._cte_cpl22 * pi * t / self._arg_cpl2 ) + self._arg_cpl25 * sin ( self._cte_cpl23 * pi * t / self._arg_cpl2 ) + self._arg_cpl26 * sin ( self._cte_cpl24 * pi * t / self._arg_cpl2 ) + self._arg_cpl27 * sin ( self._cte_cpl25 * pi * t / self._arg_cpl2 ) + self._arg_cpl28 * sin ( self._cte_cpl26 * pi * t / self._arg_cpl2 ) + self._arg_cpl29 * sin ( self._cte_cpl27 * pi * t / self._arg_cpl2 ) + self._arg_cpl30 * sin ( self._cte_cpl28 * pi * t / self._arg_cpl2 ) + self._arg_cpl31 * sin ( self._cte_cpl29 * pi * t / self._arg_cpl2 ) + self._arg_cpl32 * sin ( self._cte_cpl30 * pi * t / self._arg_cpl2 ) + self._arg_cpl33 * sin ( self._cte_cpl31 * pi * t / self._arg_cpl2 ) + self._arg_cpl34 * sin ( self._cte_cpl32 * pi * t / self._arg_cpl2 ) + self._arg_cpl35 * sin ( self._cte_cpl33 * pi * t / self._arg_cpl2 ) + self._arg_cpl36 * sin ( self._cte_cpl34 * pi * t / self._arg_cpl2 ) + self._arg_cpl37 * sin ( self._cte_cpl35 * pi * t / self._arg_cpl2 ) + self._arg_cpl38 * sin ( self._cte_cpl36 * pi * t / self._arg_cpl2 ) + self._arg_cpl39 * sin ( self._cte_cpl37 * pi * t / self._arg_cpl2 ) + self._arg_cpl40 * sin ( self._cte_cpl38 * pi * t / self._arg_cpl2 ) + self._arg_cpl41 * sin ( self._cte_cpl39 * pi * t / self._arg_cpl2 )))"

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
        complex _cte_cpl19
        complex _cte_cpl20
        complex _cte_cpl21
        complex _cte_cpl22
        complex _cte_cpl23
        complex _cte_cpl24
        complex _cte_cpl25
        complex _cte_cpl26
        complex _cte_cpl27
        complex _cte_cpl28
        complex _cte_cpl29
        complex _cte_cpl30
        complex _cte_cpl31
        complex _cte_cpl32
        complex _cte_cpl33
        complex _cte_cpl34
        complex _cte_cpl35
        complex _cte_cpl36
        complex _cte_cpl37
        complex _cte_cpl38
        complex _cte_cpl39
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
        str key23
        complex _arg_cpl23
        str key24
        complex _arg_cpl24
        str key25
        complex _arg_cpl25
        str key26
        complex _arg_cpl26
        str key27
        complex _arg_cpl27
        str key28
        complex _arg_cpl28
        str key29
        complex _arg_cpl29
        str key30
        complex _arg_cpl30
        str key31
        complex _arg_cpl31
        str key32
        complex _arg_cpl32
        str key33
        complex _arg_cpl33
        str key34
        complex _arg_cpl34
        str key35
        complex _arg_cpl35
        str key36
        complex _arg_cpl36
        str key37
        complex _arg_cpl37
        str key38
        complex _arg_cpl38
        str key39
        complex _arg_cpl39
        str key40
        complex _arg_cpl40
        str key41
        complex _arg_cpl41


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
        self._cte_cpl19 = cte[19]
        self._cte_cpl20 = cte[20]
        self._cte_cpl21 = cte[21]
        self._cte_cpl22 = cte[22]
        self._cte_cpl23 = cte[23]
        self._cte_cpl24 = cte[24]
        self._cte_cpl25 = cte[25]
        self._cte_cpl26 = cte[26]
        self._cte_cpl27 = cte[27]
        self._cte_cpl28 = cte[28]
        self._cte_cpl29 = cte[29]
        self._cte_cpl30 = cte[30]
        self._cte_cpl31 = cte[31]
        self._cte_cpl32 = cte[32]
        self._cte_cpl33 = cte[33]
        self._cte_cpl34 = cte[34]
        self._cte_cpl35 = cte[35]
        self._cte_cpl36 = cte[36]
        self._cte_cpl37 = cte[37]
        self._cte_cpl38 = cte[38]
        self._cte_cpl39 = cte[39]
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
        self.key23 = var[23]
        self.key24 = var[24]
        self.key25 = var[25]
        self.key26 = var[26]
        self.key27 = var[27]
        self.key28 = var[28]
        self.key29 = var[29]
        self.key30 = var[30]
        self.key31 = var[31]
        self.key32 = var[32]
        self.key33 = var[33]
        self.key34 = var[34]
        self.key35 = var[35]
        self.key36 = var[36]
        self.key37 = var[37]
        self.key38 = var[38]
        self.key39 = var[39]
        self.key40 = var[40]
        self.key41 = var[41]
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
        self._arg_cpl23 = args[self.key23]
        self._arg_cpl24 = args[self.key24]
        self._arg_cpl25 = args[self.key25]
        self._arg_cpl26 = args[self.key26]
        self._arg_cpl27 = args[self.key27]
        self._arg_cpl28 = args[self.key28]
        self._arg_cpl29 = args[self.key29]
        self._arg_cpl30 = args[self.key30]
        self._arg_cpl31 = args[self.key31]
        self._arg_cpl32 = args[self.key32]
        self._arg_cpl33 = args[self.key33]
        self._arg_cpl34 = args[self.key34]
        self._arg_cpl35 = args[self.key35]
        self._arg_cpl36 = args[self.key36]
        self._arg_cpl37 = args[self.key37]
        self._arg_cpl38 = args[self.key38]
        self._arg_cpl39 = args[self.key39]
        self._arg_cpl40 = args[self.key40]
        self._arg_cpl41 = args[self.key41]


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
        out._cte_cpl19 = self._cte_cpl19
        out._cte_cpl20 = self._cte_cpl20
        out._cte_cpl21 = self._cte_cpl21
        out._cte_cpl22 = self._cte_cpl22
        out._cte_cpl23 = self._cte_cpl23
        out._cte_cpl24 = self._cte_cpl24
        out._cte_cpl25 = self._cte_cpl25
        out._cte_cpl26 = self._cte_cpl26
        out._cte_cpl27 = self._cte_cpl27
        out._cte_cpl28 = self._cte_cpl28
        out._cte_cpl29 = self._cte_cpl29
        out._cte_cpl30 = self._cte_cpl30
        out._cte_cpl31 = self._cte_cpl31
        out._cte_cpl32 = self._cte_cpl32
        out._cte_cpl33 = self._cte_cpl33
        out._cte_cpl34 = self._cte_cpl34
        out._cte_cpl35 = self._cte_cpl35
        out._cte_cpl36 = self._cte_cpl36
        out._cte_cpl37 = self._cte_cpl37
        out._cte_cpl38 = self._cte_cpl38
        out._cte_cpl39 = self._cte_cpl39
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
        out.key23 = self.key23
        out._arg_cpl23 = self._arg_cpl23
        out.key24 = self.key24
        out._arg_cpl24 = self._arg_cpl24
        out.key25 = self.key25
        out._arg_cpl25 = self._arg_cpl25
        out.key26 = self.key26
        out._arg_cpl26 = self._arg_cpl26
        out.key27 = self.key27
        out._arg_cpl27 = self._arg_cpl27
        out.key28 = self.key28
        out._arg_cpl28 = self._arg_cpl28
        out.key29 = self.key29
        out._arg_cpl29 = self._arg_cpl29
        out.key30 = self.key30
        out._arg_cpl30 = self._arg_cpl30
        out.key31 = self.key31
        out._arg_cpl31 = self._arg_cpl31
        out.key32 = self.key32
        out._arg_cpl32 = self._arg_cpl32
        out.key33 = self.key33
        out._arg_cpl33 = self._arg_cpl33
        out.key34 = self.key34
        out._arg_cpl34 = self._arg_cpl34
        out.key35 = self.key35
        out._arg_cpl35 = self._arg_cpl35
        out.key36 = self.key36
        out._arg_cpl36 = self._arg_cpl36
        out.key37 = self.key37
        out._arg_cpl37 = self._arg_cpl37
        out.key38 = self.key38
        out._arg_cpl38 = self._arg_cpl38
        out.key39 = self.key39
        out._arg_cpl39 = self._arg_cpl39
        out.key40 = self.key40
        out._arg_cpl40 = self._arg_cpl40
        out.key41 = self.key41
        out._arg_cpl41 = self._arg_cpl41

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
            if self.key23 in kwargs:
                out._arg_cpl23 = kwargs[self.key23]
            if self.key24 in kwargs:
                out._arg_cpl24 = kwargs[self.key24]
            if self.key25 in kwargs:
                out._arg_cpl25 = kwargs[self.key25]
            if self.key26 in kwargs:
                out._arg_cpl26 = kwargs[self.key26]
            if self.key27 in kwargs:
                out._arg_cpl27 = kwargs[self.key27]
            if self.key28 in kwargs:
                out._arg_cpl28 = kwargs[self.key28]
            if self.key29 in kwargs:
                out._arg_cpl29 = kwargs[self.key29]
            if self.key30 in kwargs:
                out._arg_cpl30 = kwargs[self.key30]
            if self.key31 in kwargs:
                out._arg_cpl31 = kwargs[self.key31]
            if self.key32 in kwargs:
                out._arg_cpl32 = kwargs[self.key32]
            if self.key33 in kwargs:
                out._arg_cpl33 = kwargs[self.key33]
            if self.key34 in kwargs:
                out._arg_cpl34 = kwargs[self.key34]
            if self.key35 in kwargs:
                out._arg_cpl35 = kwargs[self.key35]
            if self.key36 in kwargs:
                out._arg_cpl36 = kwargs[self.key36]
            if self.key37 in kwargs:
                out._arg_cpl37 = kwargs[self.key37]
            if self.key38 in kwargs:
                out._arg_cpl38 = kwargs[self.key38]
            if self.key39 in kwargs:
                out._arg_cpl39 = kwargs[self.key39]
            if self.key40 in kwargs:
                out._arg_cpl40 = kwargs[self.key40]
            if self.key41 in kwargs:
                out._arg_cpl41 = kwargs[self.key41]

            return out
        return self

    @cython.initializedcheck(False)
    @cython.cdivision(True)
    cdef complex _call(self, double t) except *:
        return cos ( self._arg_cpl0 + ( self._arg_cpl1 * sin ( self._cte_cpl0 * pi * t / self._arg_cpl2 ) + self._arg_cpl3 * sin ( self._cte_cpl1 * pi * t / self._arg_cpl2 ) + self._arg_cpl4 * sin ( self._cte_cpl2 * pi * t / self._arg_cpl2 ) + self._arg_cpl5 * sin ( self._cte_cpl3 * pi * t / self._arg_cpl2 ) + self._arg_cpl6 * sin ( self._cte_cpl4 * pi * t / self._arg_cpl2 ) + self._arg_cpl7 * sin ( self._cte_cpl5 * pi * t / self._arg_cpl2 ) + self._arg_cpl8 * sin ( self._cte_cpl6 * pi * t / self._arg_cpl2 ) + self._arg_cpl9 * sin ( self._cte_cpl7 * pi * t / self._arg_cpl2 ) + self._arg_cpl10 * sin ( self._cte_cpl8 * pi * t / self._arg_cpl2 ) + self._arg_cpl11 * sin ( self._cte_cpl9 * pi * t / self._arg_cpl2 ) + self._arg_cpl12 * sin ( self._cte_cpl10 * pi * t / self._arg_cpl2 ) + self._arg_cpl13 * sin ( self._cte_cpl11 * pi * t / self._arg_cpl2 ) + self._arg_cpl14 * sin ( self._cte_cpl12 * pi * t / self._arg_cpl2 ) + self._arg_cpl15 * sin ( self._cte_cpl13 * pi * t / self._arg_cpl2 ) + self._arg_cpl16 * sin ( self._cte_cpl14 * pi * t / self._arg_cpl2 ) + self._arg_cpl17 * sin ( self._cte_cpl15 * pi * t / self._arg_cpl2 ) + self._arg_cpl18 * sin ( self._cte_cpl16 * pi * t / self._arg_cpl2 ) + self._arg_cpl19 * sin ( self._cte_cpl17 * pi * t / self._arg_cpl2 ) + self._arg_cpl20 * sin ( self._cte_cpl18 * pi * t / self._arg_cpl2 ) + self._arg_cpl21 * sin ( self._cte_cpl19 * pi * t / self._arg_cpl2 ) + self._arg_cpl22 * sin ( self._cte_cpl20 * pi * t / self._arg_cpl2 ) + self._arg_cpl23 * sin ( self._cte_cpl21 * pi * t / self._arg_cpl2 ) + self._arg_cpl24 * sin ( self._cte_cpl22 * pi * t / self._arg_cpl2 ) + self._arg_cpl25 * sin ( self._cte_cpl23 * pi * t / self._arg_cpl2 ) + self._arg_cpl26 * sin ( self._cte_cpl24 * pi * t / self._arg_cpl2 ) + self._arg_cpl27 * sin ( self._cte_cpl25 * pi * t / self._arg_cpl2 ) + self._arg_cpl28 * sin ( self._cte_cpl26 * pi * t / self._arg_cpl2 ) + self._arg_cpl29 * sin ( self._cte_cpl27 * pi * t / self._arg_cpl2 ) + self._arg_cpl30 * sin ( self._cte_cpl28 * pi * t / self._arg_cpl2 ) + self._arg_cpl31 * sin ( self._cte_cpl29 * pi * t / self._arg_cpl2 ) + self._arg_cpl32 * sin ( self._cte_cpl30 * pi * t / self._arg_cpl2 ) + self._arg_cpl33 * sin ( self._cte_cpl31 * pi * t / self._arg_cpl2 ) + self._arg_cpl34 * sin ( self._cte_cpl32 * pi * t / self._arg_cpl2 ) + self._arg_cpl35 * sin ( self._cte_cpl33 * pi * t / self._arg_cpl2 ) + self._arg_cpl36 * sin ( self._cte_cpl34 * pi * t / self._arg_cpl2 ) + self._arg_cpl37 * sin ( self._cte_cpl35 * pi * t / self._arg_cpl2 ) + self._arg_cpl38 * sin ( self._cte_cpl36 * pi * t / self._arg_cpl2 ) + self._arg_cpl39 * sin ( self._cte_cpl37 * pi * t / self._arg_cpl2 ) + self._arg_cpl40 * sin ( self._cte_cpl38 * pi * t / self._arg_cpl2 ) + self._arg_cpl41 * sin ( self._cte_cpl39 * pi * t / self._arg_cpl2 )))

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
            c_other._cte_cpl19 == self._cte_cpl19,
            c_other._cte_cpl20 == self._cte_cpl20,
            c_other._cte_cpl21 == self._cte_cpl21,
            c_other._cte_cpl22 == self._cte_cpl22,
            c_other._cte_cpl23 == self._cte_cpl23,
            c_other._cte_cpl24 == self._cte_cpl24,
            c_other._cte_cpl25 == self._cte_cpl25,
            c_other._cte_cpl26 == self._cte_cpl26,
            c_other._cte_cpl27 == self._cte_cpl27,
            c_other._cte_cpl28 == self._cte_cpl28,
            c_other._cte_cpl29 == self._cte_cpl29,
            c_other._cte_cpl30 == self._cte_cpl30,
            c_other._cte_cpl31 == self._cte_cpl31,
            c_other._cte_cpl32 == self._cte_cpl32,
            c_other._cte_cpl33 == self._cte_cpl33,
            c_other._cte_cpl34 == self._cte_cpl34,
            c_other._cte_cpl35 == self._cte_cpl35,
            c_other._cte_cpl36 == self._cte_cpl36,
            c_other._cte_cpl37 == self._cte_cpl37,
            c_other._cte_cpl38 == self._cte_cpl38,
            c_other._cte_cpl39 == self._cte_cpl39,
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
            c_other.key23 == self.key23,
            c_other._arg_cpl23 == self._arg_cpl23,
            c_other.key24 == self.key24,
            c_other._arg_cpl24 == self._arg_cpl24,
            c_other.key25 == self.key25,
            c_other._arg_cpl25 == self._arg_cpl25,
            c_other.key26 == self.key26,
            c_other._arg_cpl26 == self._arg_cpl26,
            c_other.key27 == self.key27,
            c_other._arg_cpl27 == self._arg_cpl27,
            c_other.key28 == self.key28,
            c_other._arg_cpl28 == self._arg_cpl28,
            c_other.key29 == self.key29,
            c_other._arg_cpl29 == self._arg_cpl29,
            c_other.key30 == self.key30,
            c_other._arg_cpl30 == self._arg_cpl30,
            c_other.key31 == self.key31,
            c_other._arg_cpl31 == self._arg_cpl31,
            c_other.key32 == self.key32,
            c_other._arg_cpl32 == self._arg_cpl32,
            c_other.key33 == self.key33,
            c_other._arg_cpl33 == self._arg_cpl33,
            c_other.key34 == self.key34,
            c_other._arg_cpl34 == self._arg_cpl34,
            c_other.key35 == self.key35,
            c_other._arg_cpl35 == self._arg_cpl35,
            c_other.key36 == self.key36,
            c_other._arg_cpl36 == self._arg_cpl36,
            c_other.key37 == self.key37,
            c_other._arg_cpl37 == self._arg_cpl37,
            c_other.key38 == self.key38,
            c_other._arg_cpl38 == self._arg_cpl38,
            c_other.key39 == self.key39,
            c_other._arg_cpl39 == self._arg_cpl39,
            c_other.key40 == self.key40,
            c_other._arg_cpl40 == self._arg_cpl40,
            c_other.key41 == self.key41,
            c_other._arg_cpl41 == self._arg_cpl41,
        ])

