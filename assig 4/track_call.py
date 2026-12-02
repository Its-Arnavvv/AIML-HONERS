def track_call(title):
    def outer(func):
        def inner(*args, **kwargs):
            print("--------------------------")
            print("Operation:", title)
            print("Values passed:", *args)

            out = func(*args, **kwargs)

            print("Final output:", out)
            print("--------------------------")

            return out
        return inner
    return outer


@track_call("Subtracting")
def sub(num1, num2):
    return num1 - num2


sub(10, 4)