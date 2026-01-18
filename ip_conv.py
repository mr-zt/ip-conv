import sys
import math
import ipaddress
from typing import List, Tuple, Optional


def ipv4_to_int(s: str) -> int:
    parts = s.split(".")
    if len(parts) != 4:
        raise ValueError("IP地址格式错误：需要4段，以点分隔")
    vals = []
    for p in parts:
        if not p.isdigit():
            raise ValueError("IP地址段必须是数字")
        v = int(p)
        if v < 0 or v > 255:
            raise ValueError("IP地址段取值必须在0-255之间")
        vals.append(v)
    return (vals[0] << 24) | (vals[1] << 16) | (vals[2] << 8) | vals[3]


def int_to_ipv4(n: int) -> str:
    if n < 0 or n > 0xFFFFFFFF:
        raise ValueError("IP整数超出范围")
    return ".".join(str((n >> s) & 0xFF) for s in (24, 16, 8, 0))


def parse_wildcard(s: str) -> Tuple[int, int]:
    if not s.endswith(".*"):
        raise ValueError("通配符格式错误：需以.*结尾")
    base = s[:-2]
    parts = [p for p in base.split(".") if p != ""]
    if len(parts) not in (1, 2, 3):
        raise ValueError("通配符格式错误：形如A.*、A.B.*或A.B.C.*")
    for p in parts:
        if not p.isdigit():
            raise ValueError("通配符格式错误：各段必须为数字")
        v = int(p)
        if v < 0 or v > 255:
            raise ValueError("通配符格式错误：各段需在0-255之间")
    if len(parts) == 3:
        start = ipv4_to_int(base + ".0")
        end = start + 255
    elif len(parts) == 2:
        start = ipv4_to_int(base + ".0.0")
        end = start + 65535
    else:
        start = ipv4_to_int(parts[0] + ".0.0.0")
        end = start + 16777215
    return start, end


def parse_range(s: str) -> Tuple[int, int]:
    if "~" not in s:
        raise ValueError("范围格式错误：需包含~")
    a, b = s.split("~", 1)
    a = a.strip()
    b = b.strip()
    start = ipv4_to_int(a)
    end = ipv4_to_int(b)
    if start > end:
        raise ValueError("范围格式错误：起始地址不能大于结束地址")
    return start, end


def parse_cidr(s: str) -> Tuple[int, int]:
    if "/" not in s:
        raise ValueError("CIDR格式错误：需包含/")
    ip_str, pfx_str = s.split("/", 1)
    ip_str = ip_str.strip()
    pfx_str = pfx_str.strip()
    if not pfx_str.isdigit():
        raise ValueError("CIDR格式错误：掩码位必须是数字")
    prefix = int(pfx_str)
    if prefix < 0 or prefix > 32:
        raise ValueError("CIDR格式错误：掩码位需在0-32之间")
    ip_int = ipv4_to_int(ip_str)
    mask = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF if prefix != 0 else 0
    network = ip_int & mask
    size = 1 << (32 - prefix) if prefix != 32 else 1
    start = network
    end = network + size - 1
    return start, end


def parse_input(s: str) -> Tuple[int, int, str]:
    t = s.strip()
    if not t:
        raise ValueError("输入为空")
    try:
        if t.endswith(".*"):
            start, end = parse_wildcard(t)
            return start, end, "wildcard"
        if "~" in t:
            start, end = parse_range(t)
            return start, end, "range"
        if "/" in t:
            start, end = parse_cidr(t)
            return start, end, "cidr"
        ip = ipv4_to_int(t)
        return ip, ip, "single"
    except ValueError as e:
        raise


def to_range_str(start: int, end: int) -> str:
    if start == end:
        return int_to_ipv4(start)
    return f"{int_to_ipv4(start)}~{int_to_ipv4(end)}"


def to_wildcard_str(start: int, end: int) -> Optional[str]:
    if start % 16777216 == 0 and end == start + 16777216 - 1:
        a = (start >> 24) & 0xFF
        return f"{a}.*"
    if start % 65536 == 0 and end == start + 65535:
        a = (start >> 24) & 0xFF
        b = (start >> 16) & 0xFF
        return f"{a}.{b}.*"
    if start % 256 == 0 and end == start + 255:
        a = (start >> 24) & 0xFF
        b = (start >> 16) & 0xFF
        c = (start >> 8) & 0xFF
        return f"{a}.{b}.{c}.*"
    return None


def cidr_decompose(start: int, end: int) -> List[Tuple[int, int]]:
    res = []
    cur = start
    while cur <= end:
        max_size = cur & -cur
        remaining = end - cur + 1
        size = max_size
        while size > remaining:
            size >>= 1
        prefix = 32 - int(math.log2(size))
        res.append((cur, prefix))
        cur += size
    return res


def to_cidr_strs(start: int, end: int) -> List[str]:
    blocks = cidr_decompose(start, end)
    return [f"{int_to_ipv4(n)}/{p}" for n, p in blocks]


def parse_range_v6(s: str) -> Tuple[int, int]:
    if "~" not in s:
        raise ValueError("IPv6范围格式错误：需包含~")
    a, b = s.split("~", 1)
    a = a.strip()
    b = b.strip()
    try:
        start_addr = ipaddress.IPv6Address(a)
        end_addr = ipaddress.IPv6Address(b)
    except ipaddress.AddressValueError:
        raise ValueError("IPv6范围格式错误：地址无效")
    start = int(start_addr)
    end = int(end_addr)
    if start > end:
        raise ValueError("范围格式错误：起始地址不能大于结束地址")
    return start, end


def parse_cidr_v6(s: str) -> Tuple[int, int]:
    if "/" not in s:
        raise ValueError("CIDR格式错误：需包含/")
    try:
        net = ipaddress.IPv6Network(s.strip(), strict=False)
    except (ipaddress.AddressValueError, ipaddress.NetmaskValueError):
        raise ValueError("CIDR格式错误：IPv6网络无效")
    start = int(net.network_address)
    end = int(net.broadcast_address)
    return start, end


def parse_wildcard_v6(s: str) -> Tuple[int, int]:
    if "*" not in s:
        raise ValueError("IPv6通配符格式错误")
    parts = s.split(":")
    star_indices = [i for i, p in enumerate(parts) if p == "*"]
    if len(star_indices) != 1 or star_indices[0] != len(parts) - 1:
        raise ValueError("IPv6通配符格式错误：目前仅支持前缀+*，如240e:97b:*")
    prefix_parts = parts[: star_indices[0]]
    if not prefix_parts:
        raise ValueError("IPv6通配符格式错误：前缀不能为空")
    for p in prefix_parts:
        if not p:
            raise ValueError("IPv6通配符格式错误：前缀段不能为空")
        try:
            v = int(p, 16)
        except ValueError:
            raise ValueError("IPv6通配符格式错误：前缀段必须为十六进制")
        if v < 0 or v > 0xFFFF:
            raise ValueError("IPv6通配符格式错误：前缀段需在0-FFFF之间")
    if len(prefix_parts) > 8:
        raise ValueError("IPv6通配符格式错误：前缀段过多")
    prefix_len = len(prefix_parts) * 16
    padded = prefix_parts + ["0"] * (8 - len(prefix_parts))
    base_addr = ":".join(padded)
    try:
        net = ipaddress.IPv6Network(base_addr + f"/{prefix_len}", strict=False)
    except (ipaddress.AddressValueError, ipaddress.NetmaskValueError):
        raise ValueError("IPv6通配符格式错误：无法构造网络")
    start = int(net.network_address)
    end = int(net.broadcast_address)
    return start, end


def parse_input_v6(s: str) -> Tuple[int, int, str]:
    t = s.strip()
    if not t:
        raise ValueError("输入为空")
    if "*" in t:
        start, end = parse_wildcard_v6(t)
        return start, end, "wildcard"
    if "~" in t:
        start, end = parse_range_v6(t)
        return start, end, "range"
    if "/" in t:
        start, end = parse_cidr_v6(t)
        return start, end, "cidr"
    try:
        addr = ipaddress.IPv6Address(t)
    except ipaddress.AddressValueError:
        raise ValueError("IPv6地址格式错误")
    v = int(addr)
    return v, v, "single"


def to_range_str_v6(start: int, end: int) -> str:
    a = str(ipaddress.IPv6Address(start))
    b = str(ipaddress.IPv6Address(end))
    if start == end:
        return a
    return f"{a}~{b}"


def to_cidr_strs_v6(start: int, end: int) -> List[str]:
    a = ipaddress.IPv6Address(start)
    b = ipaddress.IPv6Address(end)
    nets = ipaddress.summarize_address_range(a, b)
    return [str(n) for n in nets]


def convert_ipv4(s: str) -> dict:
    start, end, kind = parse_input(s)
    out = {}
    out["原始输入"] = s
    out["输入类型"] = kind
    out["范围"] = to_range_str(start, end)
    wc = to_wildcard_str(start, end)
    if wc:
        out["通配符"] = wc
    else:
        out["通配符"] = int_to_ipv4(start) if start == end else "无法用A.B.C.*精确表示该范围"
    cidrs = to_cidr_strs(start, end)
    if len(cidrs) == 1:
        out["CIDR"] = cidrs[0]
    else:
        out["CIDR"] = ", ".join(cidrs)
    return out


def convert_ipv6(s: str) -> dict:
    start, end, kind = parse_input_v6(s)
    out = {}
    out["原始输入"] = s
    out["输入类型"] = kind
    out["范围"] = to_range_str_v6(start, end)
    if kind == "wildcard":
        out["通配符"] = s
    elif start == end:
        out["通配符"] = str(ipaddress.IPv6Address(start))
    else:
        out["通配符"] = "不支持IPv6通配符精确表示该范围"
    cidrs = to_cidr_strs_v6(start, end)
    if len(cidrs) == 1:
        out["CIDR"] = cidrs[0]
    else:
        out["CIDR"] = ", ".join(cidrs)
    return out


def convert(s: str) -> dict:
    t = s.strip()
    if ":" in t:
        return convert_ipv6(t)
    return convert_ipv4(t)


def main(argv: List[str]) -> int:
    if len(argv) < 2:
        print("用法：python ip_conv.py \"125.76.82.*\" 或 \"125.76.82.1~125.76.82.255\" 或 \"125.76.82.1/24\"")
        return 1
    s = argv[1]
    try:
        res = convert(s)
        for k in ("原始输入", "输入类型", "范围", "通配符", "CIDR"):
            print(f"{k}: {res[k]}")
        return 0
    except ValueError as e:
        print(f"错误：{e}")
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
