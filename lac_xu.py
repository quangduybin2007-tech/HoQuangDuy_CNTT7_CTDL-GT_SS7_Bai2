import timeit

MAX_ID = 999999
SAMPLE = [100245, 532001, 100245, 777777, 532001, 100245, 3, 888120]


def make_turns():
    return SAMPLE[:]


def make_big_turns(n):
    return [(k * 7919) % (n // 2 + 1) * 37 % (MAX_ID + 1) for k in range(n)]


def parse_user(text):
    text = text.strip()
    message = "Mã người dùng phải là số từ 0 đến 999999"
    if not text.isascii() or not text.isdecimal():
        raise ValueError(message)
    try:
        user = int(text)
    except ValueError:
        raise ValueError(message) from None
    if user > MAX_ID:
        raise ValueError(message)
    return user


def add_turn(turns, text):
    user = parse_user(text)
    turns.append(user)
    return user


def unique_v1(turns):
    # Dò tuyến tính trong kết quả: O(n²) thời gian.
    result = []
    for user in turns:
        if user not in result:
            result.append(user)
    return result


def unique_v2(turns):
    # Đánh dấu trực tiếp theo mã: O(n + M) thời gian, O(M) bộ nhớ ngoài kết quả.
    if not turns:
        return []
    seen = [False] * (MAX_ID + 1)
    result = []
    for user in turns:
        if not seen[user]:
            seen[user] = True
            result.append(user)
    return result


def count_turns(turns, user):
    count = 0
    for code in turns:
        if code == user:
            count += 1
    return count


def benchmark(sizes, number=1):
    rows = []
    for n in sizes:
        turns = make_big_turns(n)
        time_v1 = timeit.timeit(lambda: unique_v1(turns), number=number)
        time_v2 = timeit.timeit(lambda: unique_v2(turns), number=number)
        rows.append((n, time_v1 * 1000 / number, time_v2 * 1000 / number))
    return rows
