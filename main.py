from os import environ, listdir
from sys import stdin, stdout
from _heapq import heappop, heappush
from _json import make_scanner
from gc import disable

disable()


class _ScannerContext:
    object_hook = None
    parse_int = int
    parse_float = float
    parse_constant = None
    strict = True
    object_pairs_hook = None
    memo = {}


_scan = make_scanner(_ScannerContext())
_table = bytes.maketrans(b' \n', b',,')


def _parse(data):
    # The input is plain decimal integers separated by single spaces and
    # newlines, so it becomes a JSON array by swapping separators for
    # commas; the C scanner then reads every integer in one pass.
    if data[-1:] == b'\n':
        data = data[:-1]
    return _scan('[' + data.translate(_table).decode() + ']', 0)[0]


def solve(data):
    nums = _parse(data)
    out = []
    i = 1
    for _ in range(nums[0]):
        n = nums[i]
        m = nums[i + 1]
        s = nums[i + 2]
        hubs = nums[i + 3:i + 3 + s]
        i += 3 + s
        end = i + 3 * m
        adj = [[] for _ in range(n)]
        max_w = 0
        if n <= 400 and m > 40 * n:
            best = {}
            it = iter(nums[i:end])
            for u, v, w in zip(it, it, it):
                if w > max_w:
                    max_w = w
                key = u * n + v
                old = best.get(key)
                if old is None or w < old:
                    best[key] = w
            for key, w in best.items():
                u, v = divmod(key, n)
                if u != v:
                    adj[u].append((v << 20) | w)
        else:
            it = iter(nums[i:end])
            for u, v, w in zip(it, it, it):
                if w > max_w:
                    max_w = w
                if u != v:
                    adj[u].append((v << 20) | w)
        i = end

        dist = [1 << 62] * n
        for h in hubs:
            dist[h] = 0
        count = 0
        total = 0
        if max_w <= 64:
            width = 1
            while width <= max_w:
                width <<= 1
            mask = width - 1
            buckets = [[] for _ in range(width)]
            first = buckets[0]
            for h in hubs:
                first.append(h)
            pending = s
            cur = 0
            while pending:
                bucket = buckets[cur & mask]
                while bucket:
                    u = bucket.pop()
                    pending -= 1
                    if dist[u] != cur:
                        continue
                    count += 1
                    total += cur
                    for e in adj[u]:
                        v = e >> 20
                        nd = cur + (e & 1048575)
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd & mask].append(v)
                            pending += 1
                cur += 1
        else:
            heap = sorted(hubs)
            while heap:
                x = heappop(heap)
                d = x >> 13
                u = x & 8191
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e >> 20
                    nd = d + (e & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd << 13) | v)
        out.append(str(count) + ' ' + str(total))
    return '\n'.join(out) + '\n'


def main():
    in_dir = environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        names = listdir(in_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(in_dir + '/' + name, 'rb') as f:
            data = f.read()
        result = solve(data)
        out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
        with open(out_dir + '/' + out_name, 'w') as f:
            f.write(result)
    else:
        stdout.write(solve(stdin.buffer.read()))


main()
