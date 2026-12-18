"""Text compression using a deterministic Huffman tree."""
from collections import Counter
from dataclasses import dataclass
from heapq import heappush, heappop
from itertools import count


@dataclass
class NodeTree:
    symbol: str = None
    left: object = None
    right: object = None


def huffman_code_tree(root):
    codes = {}
    stack = [(root, '')] if root else []
    while stack:
        node, path = stack.pop()
        if node.symbol is not None:
            codes[node.symbol] = path or '0'
        else:
            stack.extend([(node.right, path + '1'), (node.left, path + '0')])
    return codes


def encode(text):
    heap, serial = [], count()
    # A unique serial number breaks ties without comparing nodes.
    for ch, freq in sorted(Counter(text).items()):
        heappush(heap, (freq, next(serial), NodeTree(ch)))
    while len(heap) > 1:
        p, _, left = heappop(heap)
        q, _, right = heappop(heap)
        heappush(heap, (p + q, next(serial), NodeTree(None, left, right)))
    codes = huffman_code_tree(heap[0][2] if heap else None)
    return ''.join(codes[ch] for ch in text), codes


def decode(bits, codes):
    lookup = {value: key for key, value in codes.items()}
    result, prefix = [], ''
    for bit in bits:
        if bit not in '01':
            raise ValueError('Non-binary input')
        prefix += bit
        if prefix in lookup:
            result.append(lookup[prefix])
            prefix = ''
    if prefix:
        raise ValueError('Incomplete or invalid code')
    return ''.join(result)


def demonstrate(text):
    bits, codes = encode(text)
    print('Input:', text)
    print('Char | Count | Huffman code')
    for ch, freq in Counter(text).most_common():
        print(f'{ch!r:4} | {freq:5} | {codes[ch]}')
    print('Encoded:', bits)
    print('Decoded:', decode(bits, codes))
    print('UTF-8 bits:', len(text.encode()) * 8, 'Payload bits:', len(bits))
    padding = -len(bits) % 8
    packed = int(bits or '0', 2) << padding
    print('Packed bytes (hex):', packed.to_bytes((len(bits)+7)//8, 'big').hex())
    print('Padding bits:', padding)
    assert decode(bits, codes) == text


if __name__ == '__main__':
    demonstrate(input('Text to compress: '))
