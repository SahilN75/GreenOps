def weighted_moving_average(values, window=3):
    if window < 1:
        raise ValueError("window must be positive")
    if not values:
        return []

    result = []
    for i in range(len(values)):
        sample = values[max(0, i-window+1):i+1]
        weights = list(range(1, len(sample)+1))
        result.append(
            sum(v*w for v, w in zip(sample, weights)) / sum(weights)
        )
    return result


if __name__ == "__main__":
    readings = [700, 650, 500, 300, 200, 250, 400, 600]
    smoothed = weighted_moving_average(readings)
    print("Input intensities:", readings)
    print("WMA values:", [round(x, 2) for x in smoothed])
    print("Lowest WMA slot:", smoothed.index(min(smoothed)))
