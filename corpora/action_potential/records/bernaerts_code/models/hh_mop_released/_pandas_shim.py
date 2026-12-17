"""A minimal stand-in for the pandas DataFrame operations used by the released ephys_extractor.py
(pandas is not installed here). It covers only: DataFrame() and DataFrame(data=array, columns=[name]);
column assignment of a scalar, an array or a column; column access with .values, negation, division,
subtraction and iteration; .loc[mask, column] = values (creating a missing column as NaN, as pandas
does); .loc[row, column] reads with the default integer index; len(), .size and .empty."""
import numpy as np


class Series:
    def __init__(self, values):
        self.values = np.asarray(values)

    def _v(self, other):
        return other.values if isinstance(other, Series) else other

    def __neg__(self):
        return Series(-self.values)

    def __truediv__(self, other):
        return Series(self.values / self._v(other))

    def __sub__(self, other):
        return Series(self.values - self._v(other))

    def __add__(self, other):
        return Series(self.values + self._v(other))

    def __mul__(self, other):
        return Series(self.values * self._v(other))

    def __getitem__(self, i):
        return self.values[i]

    def __iter__(self):
        return iter(self.values.tolist())

    def __len__(self):
        return len(self.values)


class _Loc:
    def __init__(self, df):
        self.df = df

    def __setitem__(self, key, val):
        rows, col = key
        if col not in self.df._c:
            self.df._c[col] = np.full(self.df._n, np.nan)
        arr = np.asarray(self.df._c[col])
        if arr.dtype.kind not in "fc":
            arr = arr.astype(float)
        arr = arr.copy()
        arr[rows] = val
        self.df._c[col] = arr

    def __getitem__(self, key):
        rows, col = key
        return self.df._c[col][rows]


class DataFrame:
    def __init__(self, data=None, columns=None):
        self._c, self._n = {}, 0
        if data is not None:
            arr = np.asarray(data)
            self._n = len(arr)
            self._c[columns[0]] = arr

    @property
    def loc(self):
        return _Loc(self)

    def __setitem__(self, col, val):
        if isinstance(val, Series):
            val = val.values
        if np.isscalar(val) or val is None:
            self._c[col] = np.full(self._n, np.nan if val is None else val, dtype=float)
        else:
            arr = np.asarray(val)
            if self._n == 0 and not self._c:
                self._n = len(arr)
            self._c[col] = arr

    def __getitem__(self, col):
        return Series(self._c[col])

    def __contains__(self, col):
        return col in self._c

    def __len__(self):
        return self._n

    @property
    def size(self):
        return self._n * len(self._c)

    @property
    def empty(self):
        return self.size == 0

    @property
    def columns(self):
        return list(self._c)
