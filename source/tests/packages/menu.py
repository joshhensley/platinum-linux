"""Check the actual Xfce menus against installed package data."""
import gi
gi.require_version('Garcon', '1.0')
from gi.repository import Garcon

Garcon.set_environment('XFCE')


def entries(menu):
    for item in menu.get_items():
        if item.get_visible() and item.get_name() == 'Platinum':
            yield item.get_desktop_id()
    for child in menu.get_menus():
        yield from entries(child)


for name in ('xfce-applications', 'xfce-settings-manager'):
    menu = Garcon.Menu.new_for_path('/etc/xdg/menus/' + name + '.menu')
    assert menu.load(None)
    found = list(entries(menu))
    assert found == ['com.notjoshing.Platinum.desktop'], (name, found)
    print('PASS Platinum in', name)
