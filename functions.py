"""
Utility functions for the project.
"""

from typing import List

def greet(name):
    """Return a greeting message."""
    return f"Hello, {name}!"

def add(a, b):
    """Return the sum of two numbers."""
    return a + b

def subtract(a, b):
    """Return the difference of two numbers."""
    return a - b

def hasDuplicate(nums: List[int]) -> bool:
    """Check if list has duplicate values."""
    for i in range(len(nums)):
        for j in range(i+1, len(nums)):
            if nums[i]==nums[j]:
                return True
    return False

def hasDuplicateTwo(nums: List[int]) -> bool:
    """Second method to check for duplicates using sorting."""
    sorted_nums = sorted(nums)
    for i in range(1, len(sorted_nums)):
        if sorted_nums[i] == sorted_nums[i - 1]:
            return True
    return False


