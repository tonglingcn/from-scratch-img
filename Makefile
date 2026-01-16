.PHONY: all install clean

all: build

build:
	@echo "Building from-scratch-img..."

install:
	# 创建目录结构
	install -d $(DESTDIR)/opt/from-scratch-img
	install -d $(DESTDIR)/usr/bin
	install -d $(DESTDIR)/usr/share/applications
	install -d $(DESTDIR)/usr/share/icons/hicolor/16x16/apps
	install -d $(DESTDIR)/usr/share/icons/hicolor/32x32/apps
	install -d $(DESTDIR)/usr/share/icons/hicolor/48x48/apps
	install -d $(DESTDIR)/usr/share/icons/hicolor/64x64/apps
	install -d $(DESTDIR)/usr/share/icons/hicolor/128x128/apps
	install -d $(DESTDIR)/usr/share/icons/hicolor/256x256/apps
	install -d $(DESTDIR)/usr/share/icons/hicolor/512x512/apps

	# 复制主程序
	cp -r main.py $(DESTDIR)/opt/from-scratch-img/
	cp -r requirements.txt $(DESTDIR)/opt/from-scratch-img/
	cp -r src $(DESTDIR)/opt/from-scratch-img/

	# 复制桌面文件
	cp from-scratch-img.desktop $(DESTDIR)/usr/share/applications/

	# 复制图标
	cp icons/16x16.png $(DESTDIR)/usr/share/icons/hicolor/16x16/apps/from-scratch-img.png
	cp icons/32x32.png $(DESTDIR)/usr/share/icons/hicolor/32x32/apps/from-scratch-img.png
	cp icons/48x48.png $(DESTDIR)/usr/share/icons/hicolor/48x48/apps/from-scratch-img.png
	cp icons/64x64.png $(DESTDIR)/usr/share/icons/hicolor/64x64/apps/from-scratch-img.png
	cp icons/128x128.png $(DESTDIR)/usr/share/icons/hicolor/128x128/apps/from-scratch-img.png
	cp icons/256x256.png $(DESTDIR)/usr/share/icons/hicolor/256x256/apps/from-scratch-img.png
	cp icons/512x512.png $(DESTDIR)/usr/share/icons/hicolor/512x512/apps/from-scratch-img.png

	# 创建启动脚本
	echo "#!/bin/bash" > $(DESTDIR)/usr/bin/from-scratch-img
	echo "cd /opt/from-scratch-img" >> $(DESTDIR)/usr/bin/from-scratch-img
	echo "python3 main.py \"$$@\"" >> $(DESTDIR)/usr/bin/from-scratch-img
	chmod +x $(DESTDIR)/usr/bin/from-scratch-img

clean:
	@echo "Cleaning..."
