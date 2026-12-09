# Phân tích và thiết kế: hàng chờ phát nhạc Zing MP3

## 1. Input / Output

Mỗi bài được lưu trong node dưới dạng chuỗi `"MÃ_BÀI - TÊN_BÀI"`; "mã của một node" là phần trước dấu `" - "` đầu tiên.

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_song(code, title)` | `code: str`, `title: str` | `"Đã thêm: ZM001 - Bình minh trên phố"` — mã đã `strip` + viết hoa, tên đã `strip` | Bẫy 1 (thừa khoảng trắng, mã thường): vẫn trả `"Đã thêm: ZM002 - Mưa đêm"` sau khi chuẩn hóa. Bẫy 2 (trùng mã): `"Bài ZM001 đã có trong hàng chờ."`, không thêm, `size` giữ nguyên |
| `play_next()` | không có | `"Đang phát: ZM001 - Bình minh trên phố"`; node đầu bị gỡ, `head` lùi một bước, `size` giảm 1 | Bẫy 3 (hàng chờ rỗng): `"Hàng chờ đang trống, không có bài để phát."`; lấy ra bài cuối cùng thì `head = tail = None`, `size = 0` |
| `remove_song(code)` | `code: str` | `"Đã bỏ: ZM003 - Đường về nhà"`; node bị gỡ, `size` giảm 1 | Bẫy 4 (không có mã): `"Không tìm thấy bài ZM999 trong hàng chờ."`, hàng chờ giữ nguyên. Bẫy 5 (bỏ bài cuối): phải lùi `tail`, nếu không bài thêm sau sẽ mất |
| `to_lines()` | không có | `list[str]` đánh số từ 1: `["1. ZM001 - Bình minh trên phố", ...]` | Hàng chờ rỗng: `["Hàng chờ đang trống."]` (list đúng một dòng) |

Bất biến phải giữ sau **mọi** chức năng: `size` = số node thật, `tail` là node cuối (hoặc `None` khi rỗng), không có chu trình trong danh sách.

## 2. Giải pháp cho remove_song

Khi duyệt để bỏ một bài, cần theo dõi **hai node**:

- `current`: node đang xét (ứng viên cần bỏ).
- `prev`: node ngay trước `current` (khởi tạo `None`).

Vì danh sách liên kết đơn chỉ có `next`, muốn gỡ `current` phải sửa `next` của **node trước nó**; nếu chỉ giữ `current` thì không nối lại được. Khi tìm thấy:

- **`prev is None`** ⇔ `current` chính là `head` → bỏ bài **đầu**: `head = current.next`.
- **`prev is not None`** → nối tắt: `prev.next = current.next` (dùng cho cả bỏ giữa và bỏ cuối).
- **`current is tail`** ⇔ bỏ bài **cuối** → `tail = prev` (nếu hàng chờ chỉ còn đúng node này thì `prev = None`, nên `tail = None` luôn).
- Không tìm thấy (`current is None`) → không sửa gì, chỉ trả thông báo.

Ba trường hợp (ví dụ hàng chờ `ZM001 -> ZM002 -> ZM003`):

**Bỏ bài đầu (ZM001):** `prev = None`, `current = ZM001`

```plaintext
Trước:  head                tail
         |                   |
        [ZM001] -> [ZM002] -> [ZM003] -> None

Sửa:    head = current.next  ( = ZM002 )
        tail giữ nguyên vì current không phải tail

Sau:    head                tail
         |                   |
        [ZM002] -> [ZM003] -> None
```

**Bỏ bài giữa (ZM002):** `prev = ZM001`, `current = ZM002`

```plaintext
Trước:  head                          tail
         |                             |
        [ZM001] -> [ZM002] -> [ZM003] -> None

Sửa:    prev.next = current.next  ( ZM001.next = ZM003 )
        head và tail giữ nguyên

Sau:    head         tail
         |            |
        [ZM001] -> [ZM003] -> None
```

**Bỏ bài cuối (ZM003):** `prev = ZM002`, `current = tail = ZM003`

```plaintext
Trước:  head                          tail
         |                             |
        [ZM001] -> [ZM002] -> [ZM003] -> None

Sửa:    prev.next = current.next  ( = None, cắt đuôi )
        tail = prev               ( = ZM002 )

Sau:    head            tail
         |               |
        [ZM001] -> [ZM002] -> None
```

**Trường hợp hàng chờ chỉ có một bài:** `prev = None`, `current = head = tail`. Sửa `head = current.next = None`, rồi `tail = prev = None`; `size = 0` — hàng chờ rỗng hoàn toàn, lần `play_next` sau báo "đang trống".

## 3. Mã giả

Quy ước: `mã(node)` = `node.value.split(" - ", 1)[0]`.

### add_song

```plaintext
HÀM add_song(code, title):
    code  ← viết_hoa( strip(code) )
    title ← strip(title)

    NẾU tồn tại node có mã = code:            # bẫy 2
        TRẢ VỀ "Bài {code} đã có trong hàng chờ."

    node_moi ← Node("{code} - {title}")

    NẾU tail = None:                          # hàng chờ đang rỗng
        head ← node_moi
        tail ← node_moi
    NGƯỢC LẠI:
        tail.next ← node_moi                  # nối node mới vào sau node cuối
        tail ← node_moi                       # node mới thành node cuối

    size ← size + 1
    TRẢ VỀ "Đã thêm: {node_moi.value}"
```

### remove_song

```plaintext
HÀM remove_song(code):
    code ← viết_hoa( strip(code) )
    prev ← None
    current ← head

    TRONG KHI current ≠ None VÀ mã(current) ≠ code:
        prev ← current
        current ← current.next

    NẾU current = None:                       # bẫy 4: không có mã này
        TRẢ VỀ "Không tìm thấy bài {code} trong hàng chờ."

    NẾU prev = None:                          # bỏ bài đầu
        head ← current.next
    NGƯỢC LẠI:                                # bỏ bài giữa hoặc cuối
        prev.next ← current.next              # nối node trước với node sau current

    NẾU current = tail:                       # bỏ bài cuối
        tail ← prev                           # prev = None nếu hàng chờ chỉ có 1 bài

    size ← size - 1
    TRẢ VỀ "Đã bỏ: {current.value}"
```

## 4. Big-O thời gian (n là số bài đang chờ)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `add_song` | **O(n)** | Phải duyệt tìm mã trùng (bẫy 2). Bản thân thao tác nối vào cuối chỉ **O(1)** nhờ `tail`. |
| `play_next` | **O(1)** | Chỉ đọc `head`, gán `head = head.next`, cập nhật `tail`/`size`; không duyệt. |
| `remove_song` | **O(n)** | Duyệt tìm node cần bỏ; việc nối lại liên kết và cập nhật `head`/`tail`/`size` là O(1). Bỏ bài đầu là O(1) vì tìm thấy ngay. |
| `to_lines` | **O(n)** | Duyệt toàn bộ n node để tạo n dòng; cần O(n) bộ nhớ cho list kết quả (đề bắt buộc trả về list). |

Bộ nhớ phụ của cả bốn chức năng là **O(1)** (chỉ vài biến `current`, `prev`, `node`, `position`), riêng `to_lines` có thêm list kết quả đúng bằng kích thước đầu ra.
