#include <gdk/gdkx.h>
#include <libxfce4panel/libxfce4panel.h>

#define BUS_NAME "com.notjoshing.Platinum.Panel"
#define OBJECT_PATH "/com/notjoshing/Platinum/Panel"

typedef struct {
    GtkWidget *widget;
    GDBusConnection *bus;
    guint object_id;
    guint owner_id;
} MenuSlot;

static GVariant *
slot_bounds(MenuSlot *slot)
{
    GtkWidget *toplevel = gtk_widget_get_toplevel(slot->widget);
    GdkWindow *window = gtk_widget_get_window(toplevel);
    gint x, y;
    if (!GDK_IS_X11_WINDOW(window) ||
        !gtk_widget_translate_coordinates(slot->widget, toplevel, 0, 0, &x, &y))
        return g_variant_new("(uiiii)", 0u, 0, 0, 0, 0);

    return g_variant_new("(uiiii)", (guint)gdk_x11_window_get_xid(window), x, y,
                         gtk_widget_get_allocated_width(slot->widget),
                         gtk_widget_get_allocated_height(slot->widget));
}

static void
get_bounds(GDBusConnection *bus, const gchar *sender, const gchar *path,
           const gchar *interface, const gchar *method, GVariant *parameters,
           GDBusMethodInvocation *call, gpointer data)
{
    (void)bus;
    (void)sender;
    (void)path;
    (void)interface;
    (void)method;
    (void)parameters;
    g_dbus_method_invocation_return_value(call, slot_bounds(data));
}

static void
bounds_changed(GtkWidget *widget, GtkAllocation *allocation, gpointer data)
{
    (void)widget;
    (void)allocation;
    MenuSlot *slot = data;
    g_dbus_connection_emit_signal(slot->bus, NULL, OBJECT_PATH, BUS_NAME,
                                  "BoundsChanged", NULL, NULL);
}

static void
release_slot(gpointer data)
{
    MenuSlot *slot = data;
    if (slot->owner_id != 0)
        g_bus_unown_name(slot->owner_id);
    if (slot->object_id != 0)
        g_dbus_connection_unregister_object(slot->bus, slot->object_id);
    g_clear_object(&slot->bus);
    g_free(slot);
}

static void
construct(XfcePanelPlugin *plugin)
{
    if (!GDK_IS_X11_DISPLAY(gtk_widget_get_display(GTK_WIDGET(plugin))))
        return;

    /* The helper draws its popup directly on the panel. A GtkSocket creates
     * an unused X child window that can cover the panel's own background. */
    GtkWidget *spacer = gtk_box_new(GTK_ORIENTATION_HORIZONTAL, 0);
    gtk_widget_set_margin_start(spacer, 12);
    gtk_container_add(GTK_CONTAINER(plugin), spacer);
    xfce_panel_plugin_set_expand(plugin, TRUE);
    gtk_widget_show(spacer);

    /* The classic layout reserves instance 2. Other placements stay empty. */
    if (xfce_panel_plugin_get_unique_id(plugin) != 2)
        return;

    MenuSlot *slot = g_new0(MenuSlot, 1);
    slot->widget = spacer;
    g_object_set_data_full(G_OBJECT(plugin), "platinum-menu-slot", slot, release_slot);

    static const GDBusInterfaceVTable vtable = { .method_call = get_bounds };
    static const gchar interface_xml[] =
        "<node><interface name='" BUS_NAME "'>"
        "<method name='GetBounds'><arg type='u' direction='out'/>"
        "<arg type='i' direction='out'/><arg type='i' direction='out'/>"
        "<arg type='i' direction='out'/><arg type='i' direction='out'/></method>"
        "<signal name='BoundsChanged'/>"
        "</interface></node>";
    g_autoptr(GDBusNodeInfo) info = g_dbus_node_info_new_for_xml(interface_xml, NULL);
    slot->bus = g_bus_get_sync(G_BUS_TYPE_SESSION, NULL, NULL);
    if (!slot->bus)
        return;
    slot->object_id = g_dbus_connection_register_object(slot->bus, OBJECT_PATH,
        info->interfaces[0], &vtable, slot, NULL, NULL);
    if (slot->object_id != 0) {
        slot->owner_id = g_bus_own_name_on_connection(slot->bus, BUS_NAME,
            G_BUS_NAME_OWNER_FLAGS_NONE, NULL, NULL, NULL, NULL);
        g_signal_connect(spacer, "size-allocate", G_CALLBACK(bounds_changed), slot);
    }
}
XFCE_PANEL_PLUGIN_REGISTER(construct)
