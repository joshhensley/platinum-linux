CC ?= cc
PKG_CONFIG ?= pkg-config
BUILD ?= build
PREFIX ?= /usr
LIBDIR ?= $(PREFIX)/lib

PANEL_CFLAGS := $(shell $(PKG_CONFIG) --cflags libxfce4panel-2.0)
PANEL_LIBS := $(shell $(PKG_CONFIG) --libs libxfce4panel-2.0)
WNCK_CFLAGS := $(shell $(PKG_CONFIG) --cflags libwnck-3.0)
WNCK_LIBS := $(shell $(PKG_CONFIG) --libs libwnck-3.0)

all: $(BUILD)/libplatinum-switcher.so $(BUILD)/libplatinum-menubar.so

$(BUILD):
	mkdir -p "$@"

$(BUILD)/libplatinum-switcher.so: switcher.c | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -Wall -Wextra -Werror -fPIC $(PANEL_CFLAGS) $(WNCK_CFLAGS) -shared $(LDFLAGS) -o "$@" "$<" $(PANEL_LIBS) $(WNCK_LIBS)

$(BUILD)/libplatinum-menubar.so: menubar.c | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -Wall -Wextra -Werror -fPIC $(PANEL_CFLAGS) -shared $(LDFLAGS) -o "$@" "$<" $(PANEL_LIBS)

install: all
	install -D -m 755 "$(BUILD)/libplatinum-switcher.so" "$(DESTDIR)$(LIBDIR)/xfce4/panel/plugins/libplatinum-switcher.so"
	install -D -m 755 "$(BUILD)/libplatinum-menubar.so" "$(DESTDIR)$(LIBDIR)/xfce4/panel/plugins/libplatinum-menubar.so"
	install -D -m 644 platinum-switcher.desktop "$(DESTDIR)$(PREFIX)/share/xfce4/panel/plugins/platinum-switcher.desktop"
	install -D -m 644 platinum-menubar.desktop "$(DESTDIR)$(PREFIX)/share/xfce4/panel/plugins/platinum-menubar.desktop"

.PHONY: all install
