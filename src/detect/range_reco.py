"""
分区识别
"""


class RangeReco:
    def __call__(self, **kwargs):
        """
        kwargs:

        """
        labels = kwargs.get('labels', [])
        scale = kwargs.get('scale', 1)
        img_bytes = kwargs.get('img_bytes', b'')
        print(f"labels->{labels}")
        print(f"scale->{scale}")
        print(f"img->{img_bytes}")
        return ("success", "111")

if __name__ == '__main__':
    rr = RangeReco(labels=['1', '2', '3'], scale=1, img_bytes=b'123')
    rr(labels=['1', '2', '3'], scale=1, img_bytes=b'123')
