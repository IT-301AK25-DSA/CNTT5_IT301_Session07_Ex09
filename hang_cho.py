"""Hàng chờ phát nhạc: danh sách liên kết đơn, mỗi node giữ một chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class PlayQueue:
    def __init__(self):
        self.head = None    # bài sẽ phát tiếp theo
        self.tail = None    # bài cuối hàng chờ
        self.size = 0       # số bài đang chờ

    def _find(self, code):
        """Tìm node có mã code; trả về (node_trước, node) hoặc (None, None)."""
        prev = None
        current = self.head
        while current is not None:
            if current.value.split(" - ", 1)[0] == code:
                return prev, current
            prev = current
            current = current.next
        return None, None

    def add_song(self, code, title):
        """Thêm một bài vào cuối hàng chờ. Trả về thông báo (xem đề, mục 2.1)."""
        code = code.strip().upper()
        title = title.strip()

        # Bẫy 2: mã bài đã có thì không thêm
        _, found = self._find(code)
        if found is not None:
            return f"Bài {code} đã có trong hàng chờ."

        node = Node(f"{code} - {title}")
        if self.tail is None:           # hàng chờ rỗng: node vừa thêm là cả đầu lẫn cuối
            self.head = node
            self.tail = node
        else:
            self.tail.next = node       # nối node mới vào sau node cuối
            self.tail = node            # node mới trở thành node cuối
        self.size += 1
        return f"Đã thêm: {node.value}"

    def play_next(self):
        """Lấy bài ở đầu hàng chờ ra để phát. Trả về thông báo (xem đề, mục 2.2)."""
        # Bẫy 3: hàng chờ rỗng thì báo, không lỗi
        if self.head is None:
            return "Hàng chờ đang trống, không có bài để phát."

        node = self.head
        self.head = node.next           # head lùi sang bài kế tiếp
        if self.head is None:           # vừa lấy ra bài cuối cùng: hàng chờ rỗng
            self.tail = None
        self.size -= 1
        return f"Đang phát: {node.value}"

    def remove_song(self, code):
        """Bỏ bài có mã code khỏi hàng chờ. Trả về thông báo (xem đề, mục 2.3)."""
        code = code.strip().upper()

        # Bẫy 4: không tìm thấy thì giữ nguyên hàng chờ
        prev, current = self._find(code)
        if current is None:
            return f"Không tìm thấy bài {code} trong hàng chờ."

        if prev is None:                # bỏ bài đầu: head nhảy sang node kế tiếp
            self.head = current.next
        else:                           # bỏ bài giữa/cuối: nối node trước với node sau
            prev.next = current.next

        if current is self.tail:        # bỏ bài cuối: tail lùi về node trước
            self.tail = prev

        self.size -= 1
        return f"Đã bỏ: {current.value}"

    def to_lines(self):
        """Trả về list các dòng hiển thị hàng chờ (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Hàng chờ đang trống."]

        lines = []
        current = self.head
        position = 1
        while current is not None:
            lines.append(f"{position}. {current.value}")
            current = current.next
            position += 1
        return lines


if __name__ == "__main__":
    queue = PlayQueue()
    print(queue.add_song("ZM001", "Bình minh trên phố"))
    print(queue.add_song("  zm002 ", " Mưa đêm "))
    print(queue.add_song("ZM003", "Đường về nhà"))
    print(queue.add_song("zm001", "Bình minh trên phố"))
    print(queue.remove_song("ZM999"))
    print(queue.remove_song("zm003"))
    print(queue.add_song("ZM004", "Phố cũ"))
    for line in queue.to_lines():
        print(line)
    print("Số bài đang chờ:", queue.size)
    print(queue.play_next())
    print(queue.play_next())
    print(queue.play_next())
    print(queue.play_next())
    for line in queue.to_lines():
        print(line)
