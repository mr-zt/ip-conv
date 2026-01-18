import unittest
from ip_conv import convert


class TestIPConv(unittest.TestCase):
    def test_wildcard(self):
        res = convert("125.76.82.*")
        self.assertEqual(res["输入类型"], "wildcard")
        self.assertEqual(res["范围"], "125.76.82.0~125.76.82.255")
        self.assertEqual(res["通配符"], "125.76.82.*")
        self.assertEqual(res["CIDR"], "125.76.82.0/24")

    def test_range(self):
        res = convert("125.76.82.1~125.76.82.255")
        self.assertEqual(res["输入类型"], "range")
        self.assertEqual(res["范围"], "125.76.82.1~125.76.82.255")
        self.assertEqual(res["通配符"], "无法用A.B.C.*精确表示该范围")
        self.assertTrue("/" in res["CIDR"])

    def test_cidr(self):
        res = convert("125.76.82.1/24")
        self.assertEqual(res["输入类型"], "cidr")
        self.assertEqual(res["范围"], "125.76.82.0~125.76.82.255")
        self.assertEqual(res["通配符"], "125.76.82.*")
        self.assertEqual(res["CIDR"], "125.76.82.0/24")

    def test_wildcard_16(self):
        res = convert("180.114.*")
        self.assertEqual(res["输入类型"], "wildcard")
        self.assertEqual(res["范围"], "180.114.0.0~180.114.255.255")
        self.assertEqual(res["通配符"], "180.114.*")
        self.assertEqual(res["CIDR"], "180.114.0.0/16")

    def test_wildcard_8(self):
        res = convert("10.*")
        self.assertEqual(res["输入类型"], "wildcard")
        self.assertEqual(res["范围"], "10.0.0.0~10.255.255.255")
        self.assertEqual(res["通配符"], "10.*")
        self.assertEqual(res["CIDR"], "10.0.0.0/8")

    def test_single_ip_in_wildcard_target(self):
        res = convert("218.90.118.55/32")
        self.assertEqual(res["范围"], "218.90.118.55")
        self.assertEqual(res["通配符"], "218.90.118.55")
        self.assertEqual(res["CIDR"], "218.90.118.55/32")

    def test_ipv6_single(self):
        res = convert("2001:db8::1")
        self.assertEqual(res["输入类型"], "single")
        self.assertEqual(res["范围"], "2001:db8::1")
        self.assertIn("2001:db8::1", res["CIDR"])

    def test_ipv6_cidr(self):
        res = convert("2001:db8::/64")
        self.assertEqual(res["输入类型"], "cidr")
        self.assertEqual(res["范围"], "2001:db8::~2001:db8::ffff:ffff:ffff:ffff")
        self.assertEqual(res["CIDR"], "2001:db8::/64")

    def test_ipv6_range(self):
        res = convert("2001:db8::1~2001:db8::ff")
        self.assertEqual(res["输入类型"], "range")
        self.assertEqual(res["范围"], "2001:db8::1~2001:db8::ff")

    def test_ipv6_wildcard_prefix64(self):
        res = convert("240e:97b:501:202:*")
        self.assertEqual(res["输入类型"], "wildcard")
        self.assertTrue(res["范围"].startswith("240e:97b:501:202:"))
        self.assertIn("/64", res["CIDR"])

    def test_ipv6_wildcard_prefix32(self):
        res = convert("240e:978:*")
        self.assertEqual(res["输入类型"], "wildcard")
        self.assertTrue(res["范围"].startswith("240e:978:"))
        self.assertEqual(res["CIDR"], "240e:978::/32")


if __name__ == "__main__":
    unittest.main()
