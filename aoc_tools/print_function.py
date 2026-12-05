"""
Decorator for quickly printing function results
"""

__project__   = ''
__author__    = 'Dirk and Claude'
__copyright__ = ''
__version__   = '1.0.1'

import functools
import time
from typing import Any, Callable, Optional, ParamSpec, TypeVar, Union, overload

P = ParamSpec('P')
R = TypeVar('R')


def arg_repr(argument: Any) -> str:
    """
    Shortens the arguments and returns a repr string.
    """
    if isinstance(argument, list):
        if len(argument) > 4:
            return '[{}, ...]'.format(', '.join(repr(item) for item in argument[:4]))
        return repr(argument)
    return '{:.50}'.format(repr(argument))


# Usage: @print_function
@overload
def print_function(func: Callable[P, R]) -> Callable[P, R]: ...


# Usage: @print_function(...)
@overload
def print_function(
    func: None = None,
    *,
    start: bool = False,
    run_time: bool = True,
    include_args: bool = False,
    is_method: bool = False,
    prefix: str = '',
    include_output: bool = True,
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


def print_function(
    func: Optional[Callable[P, R]] = None,
    *,
    start: bool = False,
    run_time: bool = True,
    include_args: bool = False,
    is_method: bool = False,
    prefix: str = '',
    include_output: bool = True,
) -> Union[Callable[P, R], Callable[[Callable[P, R]], Callable[P, R]]]:
    """
    To be used as a decorator: e.g.
        @print_function(prefix = ' - ')
        def function(): ...

    Prints the function call arguments, results and run_time (optional). is_method needs to be set
    to True for methods for correct logging result. Setting start to True also prints the function
    call before running the function which can be useful for slow functions. Setting a prefix can
    help distinguish these console outputs from other print statements.

    Can also be called directly if no custom arguments are set:
        @print_function
        def function(): ...
    """
    def outer_decorator(function: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(function)
        def inner_decorator(*args: P.args, **kwargs: P.kwargs) -> R:
            name = getattr(function, '__name__', repr(function))
            if is_method:
                output = f'{prefix}{args[0]}.{name}'
                fun_args = args[1:]
            else:
                output = f'{prefix}{name}'
                fun_args = args

            if include_args:
                arguments = [arg_repr(val) for val in fun_args]
                arguments += [f'{key} = {arg_repr(val)}' for key, val in kwargs.items()]
                output += f"({', '.join(arguments)})"
            else:
                output += '(...)'

            if start:
                print(output)
            start_time = time.perf_counter()
            value = function(*args, **kwargs)
            seconds_passed = time.perf_counter() - start_time

            result = arg_repr(value) if include_output else '…'
            timing = f' ({seconds_passed:.6f} s)' if run_time else ''
            print(f'{output} = {result}{timing}')
            return value

        return inner_decorator

    if func is not None:
        return outer_decorator(func)
    return outer_decorator