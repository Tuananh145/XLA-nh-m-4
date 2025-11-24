"""
Ứng dụng chuyển ảnh thành tranh vẽ phác họa bút chì
Sử dụng các thuật toán xử lý ảnh tự code 100%

Tác giả: [Tên của bạn]
Ngày tạo: 2025
Mô tả: Ứng dụng chuyển ảnh thành tranh vẽ bút chì sử dụng các kỹ thuật:
    - Chuyển đổi RGB sang Grayscale (ITU-R BT.601)
    - Phát hiện cạnh Sobel
    - Làm mờ Gaussian
    - Lọc Bilateral (giữ cạnh)
    - Color Dodge Blending
"""

import numpy as np
from tkinter import Tk, Label, Button, Scale, Frame, filedialog, messagebox, HORIZONTAL, LEFT, RIGHT, TOP, BOTTOM, X, Y, BOTH, Spinbox, StringVar
from PIL import Image, ImageTk
import time


class PureAlgorithmSketchApp:
    """
    Class chính của ứng dụng chuyển ảnh thành tranh vẽ phác họa bút chì
    """
    def __init__(self, root):
        """
        Khởi tạo ứng dụng
        
        Args:
            root: Cửa sổ Tkinter chính
        """
        self.root = root
        self.root.title("Phần mềm Chuyển Ảnh thành Tranh Vẽ")
        self.root.geometry("1400x800")
        self.root.configure(bg='#f0f0f0')
        
        # Biến lưu trữ ảnh
        self.original_image = None  # Ảnh gốc
        self.gray_image = None      # Ảnh mức xám
        self.processed_image = None # Ảnh đã xử lý
        
        # Thiết lập giao diện
        self.setup_ui()
        
    def setup_ui(self):
        """
        Thiết lập giao diện người dùng (GUI)
        Bao gồm: tiêu đề, nút điều khiển, khung hiển thị ảnh, thanh điều chỉnh tham số
        """
        # Frame tiêu đề
        title_frame = Frame(self.root, bg='#8e44ad', height=60)
        title_frame.pack(side=TOP, fill=X)
        title_frame.pack_propagate(False)
        
        title_label = Label(
            title_frame, 
            text="🎨 PHẦN MỀM CHUYỂN ẢNH THÀNH TRANH VẼ 🎨",
            font=("Arial", 18, "bold"),
            bg='#8e44ad',
            fg='white'
        )
        title_label.pack(pady=10)
        
        control_frame = Frame(self.root, bg='#ecf0f1', height=80)
        control_frame.pack(side=TOP, fill=X, padx=10, pady=5)
        control_frame.pack_propagate(False)
        
        self.load_button = Button(
            control_frame,
            text="📁 Tải Ảnh Lên",
            command=self.load_image,
            font=("Arial", 12, "bold"),
            bg='#9b59b6',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            relief='raised',
            bd=3
        )
        self.load_button.pack(side=LEFT, padx=10, pady=10)
        
        self.save_button = Button(
            control_frame,
            text="💾 Lưu Ảnh",
            command=self.save_image,
            font=("Arial", 12, "bold"),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            relief='raised',
            bd=3,
            state='disabled'
        )
        self.save_button.pack(side=LEFT, padx=10, pady=10)
        
        self.process_button = Button(
            control_frame,
            text="⚡ Xử Lý Ảnh",
            command=self.process_image_manual,
            font=("Arial", 12, "bold"),
            bg='#3498db',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            relief='raised',
            bd=3,
            state='disabled'
        )
        self.process_button.pack(side=LEFT, padx=10, pady=10)
        
        self.reset_button = Button(
            control_frame,
            text="🔄 Reset",
            command=self.reset_parameters,
            font=("Arial", 12, "bold"),
            bg='#e74c3c',
            fg='white',
            padx=20,
            pady=10,
            cursor='hand2',
            relief='raised',
            bd=3,
            state='disabled'
        )
        self.reset_button.pack(side=LEFT, padx=10, pady=10)
        
        main_frame = Frame(self.root, bg='#f0f0f0')
        main_frame.pack(side=TOP, fill=BOTH, expand=True, padx=10, pady=5)
        
        image_frame = Frame(main_frame, bg='#f0f0f0')
        image_frame.pack(side=LEFT, fill=BOTH, expand=True)
        
        original_frame = Frame(image_frame, bg='white', relief='sunken', bd=2)
        original_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5, pady=5)
        
        Label(
            original_frame,
            text="Ảnh Gốc",
            font=("Arial", 14, "bold"),
            bg='white',
            fg='#2c3e50'
        ).pack(pady=5)
        
        self.original_label = Label(original_frame, bg='#bdc3c7', text="Chưa có ảnh", font=("Arial", 12))
        self.original_label.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        processed_frame = Frame(image_frame, bg='white', relief='sunken', bd=2)
        processed_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=5, pady=5)
        
        Label(
            processed_frame,
            text="Ảnh Tranh Vẽ",
            font=("Arial", 14, "bold"),
            bg='white',
            fg='#8e44ad'
        ).pack(pady=5)
        
        self.processed_label = Label(processed_frame, bg='#bdc3c7', text="Chờ xử lý", font=("Arial", 12))
        self.processed_label.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        param_frame = Frame(main_frame, bg='white', relief='raised', bd=2, width=300)
        param_frame.pack(side=RIGHT, fill=Y, padx=5, pady=5)
        param_frame.pack_propagate(False)
        
        Label(
            param_frame,
            text="⚙️ Tham Số Thuật Toán",
            font=("Arial", 14, "bold"),
            bg='white',
            fg='#8e44ad'
        ).pack(pady=10)
        
        # Tham số Gaussian Blur
        self.create_spinbox(
            param_frame,
            "Kích Thước Làm Mờ:",  # Kernel size cho Gaussian
            from_=1,
            to=51,
            default=15,
            increment=2,
            variable_name='gaussian_kernel'
        )
        
        self.create_spinbox(
            param_frame,
            "Độ Mạnh Làm Mờ:",  # Sigma cho Gaussian
            from_=1,
            to=20,
            default=3,
            increment=1,
            variable_name='gaussian_sigma'
        )
        
        # Tham số Bilateral Filter
        self.create_spinbox(
            param_frame,
            "Kích Thước Lọc Giữ Cạnh:",  # Kernel size cho Bilateral
            from_=1,
            to=25,
            default=5,
            increment=2,
            variable_name='bilateral_kernel'
        )
        
        self.create_spinbox(
            param_frame,
            "Độ Nhạy Màu Sắc:",  # Sigma color cho Bilateral
            from_=10,
            to=200,
            default=50,
            increment=5,
            variable_name='bilateral_sigma_color'
        )
        
        self.create_spinbox(
            param_frame,
            "Độ Nhạy Không Gian:",  # Sigma space cho Bilateral
            from_=10,
            to=200,
            default=50,
            increment=5,
            variable_name='bilateral_sigma_space'
        )
        
        # Tham số điều chỉnh cuối cùng
        self.create_spinbox(
            param_frame,
            "Độ Tương Phản:",  # Contrast adjustment
            from_=50,
            to=200,
            default=110,
            increment=5,
            variable_name='contrast'
        )
        
        self.create_spinbox(
            param_frame,
            "Độ Sáng:",  # Brightness adjustment
            from_=0,
            to=120,
            default=50,
            increment=5,
            variable_name='brightness'
        )
        

        
    def create_spinbox(self, parent, text, from_, to, default, increment, variable_name):
        """
        Tạo widget Spinbox để điều chỉnh tham số
        
        Args:
            parent: Widget cha
            text: Nhãn hiển thị
            from_: Giá trị tối thiểu
            to: Giá trị tối đa
            default: Giá trị mặc định
            increment: Bước nhảy
            variable_name: Tên biến lưu trữ giá trị
        """
        frame = Frame(parent, bg='white')
        frame.pack(fill=X, padx=15, pady=8)
        
        label = Label(
            frame,
            text=text,
            font=("Arial", 10, "bold"),
            bg='white',
            anchor='w',
            fg='#8e44ad'
        )
        label.pack(fill=X, pady=(0, 5))
        
        spinbox_frame = Frame(frame, bg='white')
        spinbox_frame.pack(fill=X)
        
        if 'kernel' in variable_name.lower():
            default = default if default % 2 == 1 else default + 1
        
        var = StringVar(value=str(default))
        
        spinbox = Spinbox(
            spinbox_frame,
            from_=from_,
            to=to,
            textvariable=var,
            font=("Arial", 12, "bold"),
            width=10,
            increment=increment,
            bg='#f8f9fa',
            fg='#2c3e50',
            buttonbackground='#9b59b6',
            buttoncursor='hand2',
            relief='solid',
            bd=2,
            justify='center',
            command=lambda: self.on_spinbox_change(variable_name)
        )
        spinbox.pack(side=LEFT, padx=5)
        
        spinbox.bind('<Return>', lambda e: self.on_spinbox_change(variable_name))
        spinbox.bind('<FocusOut>', lambda e: self.on_spinbox_change(variable_name))
        
        setattr(self, variable_name, var)
        setattr(self, f"{variable_name}_spinbox", spinbox)
    
    def on_spinbox_change(self, variable_name):
        """
        Xử lý khi giá trị spinbox thay đổi
        Đảm bảo kernel size luôn là số lẻ
        
        Args:
            variable_name: Tên biến spinbox
        """
        try:
            var = getattr(self, variable_name)
            value = int(var.get())
            
            # Kernel size phải là số lẻ
            if 'kernel' in variable_name.lower():
                if value % 2 == 0:
                    value = value + 1
                    var.set(str(value))
            
        except ValueError:
            pass
        
    def load_image(self):
        """
        Tải ảnh từ file và hiển thị
        Chuyển ảnh sang grayscale để chuẩn bị xử lý
        """
        file_path = filedialog.askopenfilename(
            title="Chọn ảnh",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp"),
                ("All files", "*.*")
            ]
        )
        
        if not file_path:
            return
            
        try:
            # Đọc ảnh bằng PIL
            pil_image = Image.open(file_path)
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Chuyển sang numpy array (RGB format)
            self.original_image = np.array(pil_image)
            
            if self.original_image is None:
                raise Exception("Không thể đọc file ảnh")
                
            self.gray_image = self.rgb_to_grayscale(self.original_image)
            
            # Đợi GUI render xong để lấy kích thước chính xác
            self.root.update_idletasks()
            
            self.display_image(self.original_image, self.original_label, is_original=True)
            
            # Không tự động xử lý - chờ người dùng nhấn nút
            self.processed_label.config(text="Nhấn 'Xử Lý Ảnh' để bắt đầu", bg='#bdc3c7')
            
            self.save_button.config(state='disabled')
            self.process_button.config(state='normal')
            self.reset_button.config(state='normal')
            
            messagebox.showinfo("Thành công", "Đã tải ảnh thành công!")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải ảnh:\n{str(e)}")
    
    def process_image_manual(self):
        """
        Xử lý ảnh khi người dùng nhấn nút 'Xử Lý Ảnh'
        Gọi hàm update_sketch() để thực hiện 9 bước xử lý
        """
        if self.gray_image is None:
            messagebox.showwarning("Cảnh báo", "Vui lòng tải ảnh trước!")
            return
        
        self.update_sketch()
        self.save_button.config(state='normal')
    
    def rgb_to_grayscale(self, image):
        """
        Chuyển ảnh RGB sang Grayscale theo chuẩn ITU-R BT.601
        
        Công thức: Gray = 0.299*R + 0.587*G + 0.114*B
        Nguồn: ITU-R Recommendation BT.601
        
        Args:
            image: Ảnh RGB (numpy array shape: height x width x 3)
            
        Returns:
            Ảnh grayscale (numpy array shape: height x width)
        """
        r = image[:, :, 0].astype(np.float32)
        g = image[:, :, 1].astype(np.float32)
        b = image[:, :, 2].astype(np.float32)
        
        # Công thức chuẩn ITU-R BT.601
        gray = 0.299 * r + 0.587 * g + 0.114 * b
        
        return gray.astype(np.uint8)
    
    def resize_image(self, image, width, height):
        """
        Thay đổi kích thước ảnh sử dụng PIL (thay thế cv2.resize)
        
        Args:
            image: Ảnh numpy array (grayscale hoặc RGB)
            width: Chiều rộng mới
            height: Chiều cao mới
            
        Returns:
            Ảnh đã thay đổi kích thước (numpy array)
        """
        # Chuyển numpy array sang PIL Image
        pil_image = Image.fromarray(image.astype('uint8'))
        # Resize với phương pháp LANCZOS (chất lượng cao)
        pil_image_resized = pil_image.resize((width, height), Image.LANCZOS)
        # Chuyển lại sang numpy array
        return np.array(pil_image_resized)
    
    def invert_image(self, image):
        """
        Đảo ngược màu ảnh
        
        Công thức: output = 255 - input
        
        Args:
            image: Ảnh đầu vào
            
        Returns:
            Ảnh đã đảo màu
        """
        return 255 - image
    
    def detect_edges(self, image):
        """
        Phát hiện cạnh bằng toán tử Sobel
        
        Sử dụng 2 kernel Sobel để tính gradient theo hướng X và Y
        Sobel X: phát hiện cạnh dọc
        Sobel Y: phát hiện cạnh ngang
        Magnitude = sqrt(Gx^2 + Gy^2)
        
        Nguồn: Sobel & Feldman (1968)
        
        Args:
            image: Ảnh grayscale
            
        Returns:
            Ảnh cạnh (edges)
        """
        # Kernel Sobel cho gradient X và Y
        sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
        sobel_y = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)
        
        height, width = image.shape
        padded = np.pad(image, 1, mode='reflect')
        
        edges_x = np.zeros_like(image, dtype=np.float32)
        edges_y = np.zeros_like(image, dtype=np.float32)
        
        # Tính gradient theo X và Y
        for i in range(height):
            for j in range(width):
                region = padded[i:i+3, j:j+3].astype(np.float32)
                edges_x[i, j] = np.sum(region * sobel_x)
                edges_y[i, j] = np.sum(region * sobel_y)
        
        # Tính magnitude (độ lớn gradient)
        edges = np.sqrt(edges_x**2 + edges_y**2)
        
        # Tăng cường độ đậm của edges
        edges = edges * 2.5
        edges = np.clip(edges, 0, 255).astype(np.uint8)
        
        return edges
    
    def create_gaussian_kernel(self, size, sigma):
        """
        Tạo kernel Gaussian 2D
        
        Công thức: G(x,y) = (1/(2πσ²)) * e^(-(x²+y²)/(2σ²))
        
        Args:
            size: Kích thước kernel (phải là số lẻ)
            sigma: Độ lệch chuẩn (điều khiển độ mờ)
            
        Returns:
            Kernel Gaussian đã normalize (tổng = 1)
        """
        size = size if size % 2 == 1 else size + 1
        
        center = size // 2
        kernel = np.zeros((size, size), dtype=np.float32)
        
        # Tính giá trị Gaussian cho mỗi vị trí trong kernel
        for i in range(size):
            for j in range(size):
                x = i - center
                y = j - center
                # Công thức Gaussian: e^(-(x²+y²)/(2σ²))
                kernel[i, j] = np.exp(-(x*x + y*y) / (2 * sigma * sigma))
        
        # Normalize để tổng = 1 (bảo toàn độ sáng)
        kernel = kernel / np.sum(kernel)
        
        return kernel
    
    def apply_convolution(self, image, kernel):
        """
        Áp dụng phép tích chập (convolution) 2D
        
        Phép tích chập là phép toán cơ bản trong xử lý ảnh:
        Output[i,j] = Σ Σ Input[i+m, j+n] * Kernel[m,n]
        
        Args:
            image: Ảnh đầu vào
            kernel: Kernel tích chập
            
        Returns:
            Ảnh sau khi áp dụng convolution
        """
        height, width = image.shape
        k_height, k_width = kernel.shape
        pad_h = k_height // 2
        pad_w = k_width // 2
        
        padded = np.pad(image, ((pad_h, pad_h), (pad_w, pad_w)), mode='reflect')
        
        output = np.zeros((height, width), dtype=np.float32)
        
        # Duyệt qua từng pixel
        for i in range(height):
            for j in range(width):
                # Lấy vùng ảnh tương ứng
                region = padded[i:i+k_height, j:j+k_width]
                # Tính tích chập (nhân từng phần tử rồi cộng lại)
                output[i, j] = np.sum(region * kernel)
            
            # Hiển thị tiến trình
            if (i + 1) % max(1, height // 5) == 0:
                progress = int((i + 1) / height * 100)
                print(f"    Convolution: {progress}%", end='\r')
        
        print()
        return np.clip(output, 0, 255).astype(np.uint8)
    
    def gaussian_blur(self, image, kernel_size, sigma):
        """
        Làm mờ ảnh bằng Gaussian filter
        
        Gaussian blur giúp làm mịn ảnh, giảm nhiễu
        Dùng kernel Gaussian để thực hiện convolution
        
        Args:
            image: Ảnh đầu vào
            kernel_size: Kích thước kernel
            sigma: Độ lệch chuẩn
            
        Returns:
            Ảnh đã làm mờ
        """
        kernel = self.create_gaussian_kernel(kernel_size, sigma)
        
        blurred = self.apply_convolution(image, kernel)
        
        return blurred
    
    def bilateral_filter_optimized(self, image, d, sigma_color, sigma_space):
        """
        Lọc Bilateral - Làm mịn ảnh nhưng vẫn giữ cạnh
        
        Bilateral filter kết hợp 2 yếu tố:
        1. Spatial weight: khoảng cách vị trí (giống Gaussian)
        2. Range weight: chênh lệch cường độ màu
        
        Công thức: BF[I]_p = Σ w(p,q) * I_q / Σ w(p,q)
        Trong đó: w(p,q) = exp(-||p-q||²/(2σ_s²)) * exp(-||I_p-I_q||²/(2σ_r²))
        
        Nguồn: Tomasi & Manduchi (1998)
        
        Args:
            image: Ảnh đầu vào
            d: Đường kính vùng lọc
            sigma_color: Sigma cho range (màu sắc)
            sigma_space: Sigma cho spatial (không gian)
            
        Returns:
            Ảnh đã lọc bilateral
        """
        height, width = image.shape
        
        # Tối ưu: giảm kích thước ảnh nếu quá lớn
        scale_factor = 1.0
        if max(height, width) > 500:
            scale_factor = 500.0 / max(height, width)
            new_h = int(height * scale_factor)
            new_w = int(width * scale_factor)
            # Resize nhỏ lại để tăng tốc (dùng PIL thay scipy)
            image_small = self.resize_image(image, new_w, new_h)
            print(f"  📉 Downsampling: {height}x{width} → {new_h}x{new_w} (tăng tốc x{1/scale_factor:.1f})")
        else:
            image_small = image
        
        h_small, w_small = image_small.shape
        
        # Bán kính filter
        radius = d // 2
        
        spatial_weights = np.zeros((d, d), dtype=np.float32)
        for ki in range(-radius, radius + 1):
            for kj in range(-radius, radius + 1):
                spatial_dist = ki*ki + kj*kj
                spatial_weights[ki + radius, kj + radius] = np.exp(
                    -spatial_dist / (2 * sigma_space * sigma_space)
                )
        
        padded = np.pad(image_small, radius, mode='reflect')
        output = np.zeros_like(image_small, dtype=np.float32)
        
        print("  🚀 Bilateral Filter tối ưu (nhanh hơn 10-20x)...")
        
        batch_size = 50 
        
        for batch_start in range(0, h_small, batch_size):
            batch_end = min(batch_start + batch_size, h_small)
            
            for i in range(batch_start, batch_end):
                for j in range(w_small):
                    # Giá trị pixel trung tâm
                    center_value = padded[i + radius, j + radius]
                    
                    region = padded[i:i+d, j:j+d].astype(np.float32)
                    
                    value_diffs = region - float(center_value)
                    range_weights = np.exp(
                        -(value_diffs * value_diffs) / (2 * sigma_color * sigma_color)
                    )
                    
                    # Combine weights
                    combined_weights = spatial_weights * range_weights
                    
                    # Tính output
                    weight_sum = np.sum(combined_weights)
                    if weight_sum > 0:
                        output[i, j] = np.sum(region * combined_weights) / weight_sum
                    else:
                        output[i, j] = center_value
            
            progress = int((batch_end) / h_small * 100)
            print(f"    Tiến độ: {progress}%", end='\r')
        
        print()
        
        
        if scale_factor < 1.0:
            # Upsampling lại về kích thước gốc (dùng PIL thay scipy)
            output = self.resize_image(output, width, height)
            print(f"  📈 Upsampling: {h_small}x{w_small} → {height}x{width}")
        
        return np.clip(output, 0, 255).astype(np.uint8)
    
    def bilateral_filter(self, image, d, sigma_color, sigma_space):
        """Wrapper cho bilateral filter tối ưu"""
        return self.bilateral_filter_optimized(image, d, sigma_color, sigma_space)
    
    def color_dodge(self, base, blend):
        """
        Pha trộn Color Dodge - Tạo hiệu ứng phác họa bút chì
        
        Color Dodge là blend mode của Photoshop:
        - Làm sáng base layer dựa trên blend layer
        - Công thức: result = base / (255 - blend) * 255
        - Nếu blend = 255 thì result = 255 (trắng hoàn toàn)
        
        Trong xử lý ảnh phác họa:
        - base: ảnh grayscale gốc
        - blend: ảnh đã làm mờ và đảo ngược
        - Kết quả: hiệu ứng phác họa bút chì
        
        Args:
            base: Ảnh base (ảnh gốc grayscale)
            blend: Ảnh blend (ảnh đã làm mờ, đảo ngược)
            
        Returns:
            Ảnh sau khi color dodge
        """
        base_float = base.astype(np.float32)
        blend_float = blend.astype(np.float32)
        
        inverted_blend = 255.0 - blend_float
        
        inverted_blend = np.where(inverted_blend == 0, 1, inverted_blend)
        
        result = (base_float / inverted_blend) * 255.0
        
        result = np.clip(result, 0, 255)
        
        return result.astype(np.uint8)
    
    def apply_threshold(self, image, threshold_value):
        """
        Áp dụng ngưỡng (thresholding)
        
        Chuyển ảnh grayscale thành ảnh nhị phân (đen/trắng)
        - Pixel > threshold → 255 (trắng)
        - Pixel <= threshold → 0 (đen)
        
        Args:
            image: Ảnh grayscale
            threshold_value: Giá trị ngưỡng (0-255)
            
        Returns:
            Ảnh nhị phân
        """
        output = np.zeros_like(image, dtype=np.uint8)
        
        output[image > threshold_value] = 255
        output[image <= threshold_value] = 0
        
        return output
    
    def adjust_contrast(self, image, contrast_factor):
        """
        Điều chỉnh độ tương phản
        
        Công thức: output = (input - 128) * factor + 128
        - factor > 1: tăng tương phản
        - factor < 1: giảm tương phản
        - Trừ và cộng 128 để giữ điểm giữa không đổi
        
        Args:
            image: Ảnh đầu vào
            contrast_factor: Hệ số tương phản (0.5-2.0 thông thường)
            
        Returns:
            Ảnh đã điều chỉnh tương phản
        """
        img_float = image.astype(np.float32)
        
        # Công thức điều chỉnh tương phản
        adjusted = (img_float - 128.0) * contrast_factor + 128.0
        
        adjusted = np.clip(adjusted, 0, 255)
        
        return adjusted.astype(np.uint8)
    
    def median_filter(self, image, kernel_size=3):
        """
        Lọc Median - Giảm nhiễu salt-and-pepper
        
        Thay thế mỗi pixel bằng giá trị trung vị (median) 
        của các pixel xung quanh trong vùng kernel
        
        Args:
            image: Ảnh đầu vào
            kernel_size: Kích thước kernel (thường là 3 hoặc 5)
            
        Returns:
            Ảnh đã lọc median
        """
        height, width = image.shape
        pad = kernel_size // 2
        padded = np.pad(image, pad, mode='reflect')
        output = np.zeros_like(image, dtype=np.uint8)
        
        for i in range(height):
            for j in range(width):
                region = padded[i:i+kernel_size, j:j+kernel_size]
                output[i, j] = np.median(region)
        
        return output
    
    def update_sketch(self):
        """
        Hàm chính - Thực hiện 9 bước xử lý ảnh thành phác họa bút chì
        
        9 bước xử lý:
        1. Đảo ngược ảnh xám
        2. Gaussian Blur (làm mờ)
        3. Bilateral Filter (làm mịn giữ cạnh)
        4. Đảo ngược ảnh đã làm mờ
        5. Phát hiện cạnh (Sobel)
        6. Color Dodge Blending
        7. Kết hợp nét vẽ cạnh (nhân với gamma correction)
        8. Điều chỉnh Contrast
        9. Điều chỉnh Độ sáng + Thêm Noise
        """
        if self.gray_image is None:
            return
            
        try:
            gaussian_kernel = int(self.gaussian_kernel.get())
            if gaussian_kernel % 2 == 0:
                gaussian_kernel += 1
            gaussian_sigma = int(self.gaussian_sigma.get())
            
            bilateral_kernel = int(self.bilateral_kernel.get())
            if bilateral_kernel % 2 == 0:
                bilateral_kernel += 1
            sigma_color = int(self.bilateral_sigma_color.get())
            sigma_space = int(self.bilateral_sigma_space.get())
            
            contrast = int(self.contrast.get()) / 100.0
            brightness = int(self.brightness.get())
            
            print("\n" + "="*60)
            print("BẮT ĐẦU XỬ LÝ ")
            print("="*60)
            
            total_start = time.time()

            print("\n[1/9] Đảo ngược ảnh xám...")
            t1 = time.time()
            inverted_gray = self.invert_image(self.gray_image)
            print(f"  ✓ Hoàn thành ({time.time()-t1:.2f}s)")
            
            print(f"\n[2/9] Gaussian Blur (kernel={gaussian_kernel}, sigma={gaussian_sigma})...")
            t2 = time.time()
            blurred = self.gaussian_blur(inverted_gray, gaussian_kernel, gaussian_sigma)
            print(f"  ✓ Hoàn thành ({time.time()-t2:.2f}s)")
            
            print(f"\n[3/9] Bilateral Filter (d={bilateral_kernel})...")
            t3 = time.time()
            blurred = self.bilateral_filter(blurred, bilateral_kernel, sigma_color, sigma_space)
            print(f"  ✓ Hoàn thành ({time.time()-t3:.2f}s)")
            
            print("\n[4/9] Đảo ngược ảnh đã làm mờ...")
            t4 = time.time()
            inverted_blurred = self.invert_image(blurred)
            print(f"  ✓ Hoàn thành ({time.time()-t4:.2f}s)")
            
            print("\n[5/9] Phát hiện cạnh (tạo nét vẽ)...")
            t5 = time.time()
            edges = self.detect_edges(self.gray_image)
            edges_inv = 255 - edges
            print(f"  ✓ Hoàn thành ({time.time()-t5:.2f}s)")
            
            print("\n[6/9] Color Dodge Blending...")
            t6 = time.time()
            if inverted_blurred.shape != self.gray_image.shape:
                inverted_blurred = self.resize_image(inverted_blurred, self.gray_image.shape[1], self.gray_image.shape[0])
            sketch = self.color_dodge(self.gray_image, inverted_blurred)
            print(f"  ✓ Hoàn thành ({time.time()-t6:.2f}s)")
            
            print("\n[7/9] Kết hợp nét vẽ cạnh...")
            t7 = time.time()
            if edges_inv.shape != sketch.shape:
                edges_inv = self.resize_image(edges_inv, sketch.shape[1], sketch.shape[0])
            
            # Normalize edges về [0, 1]
            edges_inv_normalized = edges_inv.astype(np.float32) / 255.0
            # Áp dụng gamma correction (power 0.6) để làm mềm nét vẽ
            edges_inv_normalized = np.power(edges_inv_normalized, 0.6)
            
            # Nhân sketch với edges đã xử lý (thay thế cv2.multiply bằng numpy)
            sketch = np.multiply(sketch.astype(np.float32) / 255.0, edges_inv_normalized)
            sketch = (sketch * 255).astype(np.uint8)
            print(f"  ✓ Hoàn thành ({time.time()-t7:.2f}s)")
            
            print(f"\n[8/9] Điều chỉnh Contrast (factor={contrast})...")
            t8 = time.time()
            # Tăng độ tương phản để nét vẽ rõ hơn
            sketch = self.adjust_contrast(sketch, contrast)
            print(f"  ✓ Hoàn thành ({time.time()-t8:.2f}s)")
            
            print(f"\n[9/9] Điều chỉnh Độ sáng (brightness={brightness})...")
            t9 = time.time()
            # Thêm độ sáng
            sketch = np.clip(sketch.astype(np.int16) + brightness, 0, 255).astype(np.uint8)
            # Thêm noise nhẹ để tạo hiệu ứng giấy tự nhiên
            noise = np.random.normal(0, 2, sketch.shape).astype(np.int16)
            sketch = np.clip(sketch.astype(np.int16) + noise, 0, 255).astype(np.uint8)
            print(f"  ✓ Hoàn thành ({time.time()-t9:.2f}s)")
            
            total_time = time.time() - total_start
            
            print("\n" + "="*60)
            print(f"⚡ HOÀN THÀNH - Thời gian xử lý: {total_time:.2f} giây")
            print("="*60 + "\n")
            
            self.processed_image = sketch
            self.display_image(sketch, self.processed_label, is_original=False)
            
        except Exception as e:
            print(f"\n❌ LỖI: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def display_image(self, image, label, is_original=False):
        """
        Hiển thị ảnh lên Label trong GUI
        
        Tự động resize ảnh để vừa với khung hiển thị
        Chuyển đổi định dạng cho Tkinter
        
        Args:
            image: Ảnh cần hiển thị (numpy array)
            label: Label widget để hiển thị
            is_original: True nếu là ảnh gốc
        """
        try:
            # Đợi GUI cập nhật để lấy kích thước chính xác
            self.root.update_idletasks()
            label.update()
            
            max_width = label.winfo_width() - 20
            max_height = label.winfo_height() - 20
            
            # Nếu vẫn chưa có kích thước (GUI chưa render), dùng giá trị mặc định
            if max_width <= 0 or max_height <= 0:
                max_width = 600
                max_height = 600
                print(f"⚠️ Cảnh báo: Khung chưa render, dùng kích thước mặc định {max_width}×{max_height}")
            
            # Ảnh đã là RGB từ PIL, không cần chuyển đổi
            if len(image.shape) == 3:
                image_rgb = image
            else:
                image_rgb = image
                
            # Resize để vừa khung
            height, width = image_rgb.shape[:2]
            ratio = min(max_width / width, max_height / height)
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            
            pil_image = Image.fromarray(image_rgb)
            pil_image = pil_image.resize((new_width, new_height), Image.LANCZOS)
            
            # Chuyển sang PhotoImage cho Tkinter
            photo = ImageTk.PhotoImage(pil_image)
            
            label.config(image=photo, text="")
            label.image = photo  # Giữ reference để tránh bị garbage collect
                
        except Exception as e:
            print(f"Lỗi khi hiển thị ảnh: {str(e)}")
            label.config(text=f"Lỗi hiển thị: {str(e)}")
    
    def save_image(self):
        """
        Lưu ảnh đã xử lý ra file
        Hỗ trợ các định dạng: PNG, JPEG
        """
        if self.processed_image is None:
            messagebox.showwarning("Cảnh báo", "Chưa có ảnh để lưu!")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Lưu ảnh",
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("All files", "*.*")
            ]
        )
        
        if not file_path:
            return
            
        try:
            # Chuyển từ numpy array sang PIL Image để lưu
            pil_image = Image.fromarray(self.processed_image.astype('uint8'))
            pil_image.save(file_path)
            messagebox.showinfo("Thành công", f"Đã lưu ảnh tại:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lưu ảnh:\n{str(e)}")
    
    def reset_parameters(self):
        """
        Đặt lại tất cả tham số về giá trị mặc định
        """
        # Giá trị mặc định cho các tham số
        self.gaussian_kernel.set("15")
        self.gaussian_sigma.set("3")
        self.bilateral_kernel.set("5")
        self.bilateral_sigma_color.set("50")
        self.bilateral_sigma_space.set("50")
        self.contrast.set("110")
        self.brightness.set("50")
        
        # Reset về trạng thái chưa xử lý
        if self.gray_image is not None:
            self.processed_label.config(text="Nhấn 'Xử Lý Ảnh' để bắt đầu", bg='#bdc3c7')
            self.save_button.config(state='disabled')
        
        messagebox.showinfo("Thành công", "Đã đặt lại tất cả tham số!")


def main():
    """
    Hàm chính - Khởi tạo và chạy ứng dụng
    """
    root = Tk()
    app = PureAlgorithmSketchApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
