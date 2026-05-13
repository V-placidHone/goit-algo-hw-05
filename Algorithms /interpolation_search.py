def interpolation_search(arr, x):
    low = 0
    high = len(arr) - 1

    while low <= high and x >= arr[low] and x <= arr[high]:
        index = low + int(((float(high - low) / (arr[high] - arr[low])) * (x - arr[low])))
        if arr[index] == x:
            return index
        if arr[index] < x:
            low = index + 1
        else:
            high = index - 1

    return -1


if __name__ == "__main__":
    # Example usage
    # The array must be sorted for interpolation search to work correctly, 
    arr = [1, 2, 3,4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

    # The element to search for 
    x = int(input("Enter the element to search for: from 1 to 100: "))
    result = interpolation_search(arr, x)
    if result != -1:
        print(f"Element found at index: {result}")
    else:
        print("Element not found in array.")