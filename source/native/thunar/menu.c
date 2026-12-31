/* Thunarx extension for the optional Platinum menu bar on X11. */
#include <gio/gio.h>
#include <gdk/gdkx.h>
#include <gtk/gtk.h>
#include <gmodule.h>
#include <unistd.h>

#define CLIENT "com.notjoshing.Platinum.MenuBar"
#define PATH "/com/notjoshing/Platinum/Thunar"
#define IFACE "com.notjoshing.Platinum.Thunar"

static guint watch, name_id, registration;
static guint32 next_token;
static GDBusNodeInfo *interface;
static GDBusConnection *connection;
static GHashTable *items;
static gchar *client_sender;

static const gchar xml[] =
    "<node><interface name='" IFACE "'>"
    "<method name='List'><arg type='u' direction='in'/>"
    "<arg type='u' direction='in'/>"
    "<arg type='a(usbbby)' direction='out'/></method>"
    "<method name='Activate'><arg type='u' direction='in'/>"
    "<arg type='u' direction='in'/></method>"
    "</interface></node>";

static void
free_item(gpointer data)
{
    GWeakRef *ref = data;
    g_weak_ref_clear(ref);
    g_free(ref);
}

static GtkWidget *
find_bar(GtkWidget *widget, guint depth)
{
    if (GTK_IS_MENU_BAR(widget))
        return widget;
    if (depth == 0 || !GTK_IS_CONTAINER(widget))
        return NULL;
    GtkWidget *bar = NULL;
    GList *children = gtk_container_get_children(GTK_CONTAINER(widget));
    for (GList *child = children; child && !bar; child = child->next)
        bar = find_bar(child->data, depth - 1);
    g_list_free(children);
    return bar;
}

static GtkWidget *
focused_bar(guint32 xid)
{
    /* GTK keyboard grabs may clear GtkWindow:is-active while the window
     * manager still reports the same foreground window. */
    GdkScreen *screen = gdk_screen_get_default();
    G_GNUC_BEGIN_IGNORE_DEPRECATIONS
    g_autoptr(GdkWindow) active = gdk_screen_get_active_window(screen);
    G_GNUC_END_IGNORE_DEPRECATIONS
    if (!active || !GDK_IS_X11_WINDOW(active) || gdk_x11_window_get_xid(active) != xid)
        return NULL;
    GtkWidget *bar = NULL;
    GList *windows = gtk_window_list_toplevels();
    for (GList *item = windows; item && !bar; item = item->next) {
        GtkWidget *window = item->data;
        if (g_strcmp0(G_OBJECT_TYPE_NAME(window), "ThunarWindow") != 0)
            continue;
        GdkWindow *surface = gtk_widget_get_window(window);
        if (surface && GDK_IS_X11_WINDOW(surface) && gdk_x11_window_get_xid(surface) == xid)
            bar = find_bar(window, 5);
    }
    g_list_free(windows);
    return bar;
}

/* Follow submenu attach widgets to validate the command's owning window. */
static gboolean
belongs_to(GtkWidget *item, GtkWidget *bar)
{
    for (guint depth = 0; item && depth < 14; ++depth) {
        if (item == bar)
            return TRUE;
        if (GTK_IS_MENU(item))
            item = gtk_menu_get_attach_widget(GTK_MENU(item));
        else
            item = gtk_widget_get_parent(item);
    }
    return FALSE;
}

/* The panel can keep a window's headings for its entire lifetime. Retire
 * commands from the previous popup without invalidating those headings. */
static gboolean
discard_command(gpointer key, gpointer value, gpointer bar)
{
    (void)key;
    GtkWidget *item = g_weak_ref_get(value);
    gboolean discard = !item || gtk_widget_get_parent(item) != bar;
    g_clear_object(&item);
    return discard;
}

static void
list_children(GtkWidget *menu, GVariantBuilder *builder)
{
    GList *children = gtk_container_get_children(GTK_CONTAINER(menu));
    guint count = 0;
    for (GList *child = children; child && count < 160; child = child->next) {
        GtkWidget *item = child->data;
        if (!GTK_IS_MENU_ITEM(item) || !gtk_widget_get_visible(item))
            continue;
        gboolean separator = GTK_IS_SEPARATOR_MENU_ITEM(item);
        const gchar *label = separator ? "" : gtk_menu_item_get_label(GTK_MENU_ITEM(item));
        if (!label || (!separator && !*label))
            continue;
        guint32 token = 0;
        gboolean checked = GTK_IS_CHECK_MENU_ITEM(item);
        if (!separator) {
            GWeakRef *ref = g_new0(GWeakRef, 1);
            g_weak_ref_init(ref, item);
            if (++next_token == 0)
                ++next_token;
            token = next_token;
            g_hash_table_insert(items, GUINT_TO_POINTER(token), ref);
        }
        guint8 kind = separator ? 3 : GTK_IS_RADIO_MENU_ITEM(item) ? 2 : checked ? 1 : 0;
        g_variant_builder_add(builder, "(usbbby)", token, label,
            gtk_menu_item_get_submenu(GTK_MENU_ITEM(item)) != NULL,
            gtk_widget_is_sensitive(item),
            checked && gtk_check_menu_item_get_active(GTK_CHECK_MENU_ITEM(item)), kind);
        ++count;
    }
}

static void
call(GDBusConnection *bus, const gchar *sender, const gchar *path, const gchar *iface,
     const gchar *method, GVariant *parameters, GDBusMethodInvocation *invocation, gpointer data)
{
    (void)bus;
    (void)path;
    (void)iface;
    (void)data;
    guint32 xid, token;
    g_variant_get(parameters, "(uu)", &xid, &token);
    GtkWidget *bar = g_strcmp0(sender, client_sender) == 0 ? focused_bar(xid) : NULL;
    GWeakRef *ref = token ? g_hash_table_lookup(items, GUINT_TO_POINTER(token)) : NULL;
    GtkWidget *item = ref && bar ? g_weak_ref_get(ref) : NULL;
    gboolean valid = item && belongs_to(item, bar) && gtk_widget_get_visible(item);
    if (bar && g_str_equal(method, "List") && (!token || valid)) {
        GtkWidget *menu = token ? gtk_menu_item_get_submenu(GTK_MENU_ITEM(item)) : bar;
        if (menu) {
            GVariantBuilder builder;
            g_variant_builder_init(&builder, G_VARIANT_TYPE("a(usbbby)"));
            if (menu == bar)
                g_hash_table_remove_all(items);
            else if (gtk_widget_get_parent(item) == bar || g_hash_table_size(items) > 4096)
                g_hash_table_foreach_remove(items, discard_command, bar);
            if (menu != bar && !gtk_widget_get_mapped(menu)) {
                /* Thunar fills its native menu in the show signal. Preserve
                 * the visibility it had before the callback. */
                gboolean visible = gtk_widget_get_visible(menu);
                g_signal_emit_by_name(menu, "show");
                gtk_widget_set_visible(menu, visible);
            }
            list_children(menu, &builder);
            g_dbus_method_invocation_return_value(invocation, g_variant_new("(a(usbbby))", &builder));
            g_clear_object(&item);
            return;
        }
    }
    if (bar && valid && g_str_equal(method, "Activate") &&
        gtk_widget_is_sensitive(item) && !gtk_menu_item_get_submenu(GTK_MENU_ITEM(item))) {
        /* A command may open a modal dialog. Return before running its signal. */
        g_dbus_method_invocation_return_value(invocation, NULL);
        gtk_menu_item_activate(GTK_MENU_ITEM(item));
    } else {
        g_dbus_method_invocation_return_error_literal(invocation, G_IO_ERROR, G_IO_ERROR_FAILED,
            "The command or its focused Thunar window is unavailable");
    }
    g_clear_object(&item);
}

static const GDBusInterfaceVTable vtable = { .method_call = call };

static void
vanished(GDBusConnection *bus, const gchar *name, gpointer data)
{
    (void)bus;
    (void)name;
    (void)data;
    if (name_id)
        g_bus_unown_name(name_id);
    if (registration)
        g_dbus_connection_unregister_object(connection, registration);
    name_id = registration = 0;
    g_clear_pointer(&items, g_hash_table_unref);
    g_clear_pointer(&client_sender, g_free);
    g_clear_object(&connection);
}

static void
appeared(GDBusConnection *bus, const gchar *name, const gchar *owner, gpointer data)
{
    (void)data;
    vanished(bus, name, NULL);
    connection = g_object_ref(bus);
    client_sender = g_strdup(owner);
    items = g_hash_table_new_full(g_direct_hash, g_direct_equal, NULL, free_item);
    registration = g_dbus_connection_register_object(bus, PATH, interface->interfaces[0],
                                                      &vtable, NULL, NULL, NULL);
    if (!registration)
        return;
    g_autofree gchar *service = g_strdup_printf(IFACE ".p%ld", (long)getpid());
    name_id = g_bus_own_name_on_connection(bus, service, G_BUS_NAME_OWNER_FLAGS_DO_NOT_QUEUE,
                                          NULL, NULL, NULL, NULL);
}

G_MODULE_EXPORT void
thunar_extension_initialize(gpointer plugin)
{
    if (!GDK_IS_X11_DISPLAY(gdk_display_get_default()))
        return;
    /* Thunarx retains the provider module while D-Bus callbacks are registered. */
    g_object_set(plugin, "resident", TRUE, NULL);
    interface = g_dbus_node_info_new_for_xml(xml, NULL);
    watch = g_bus_watch_name(G_BUS_TYPE_SESSION, CLIENT, G_BUS_NAME_WATCHER_FLAGS_NONE,
                             appeared, vanished, NULL, NULL);
}

G_MODULE_EXPORT void
thunar_extension_shutdown(void)
{
    if (watch)
        g_bus_unwatch_name(watch);
    watch = 0;
    vanished(NULL, NULL, NULL);
    g_clear_pointer(&interface, g_dbus_node_info_unref);
}

G_MODULE_EXPORT void
thunar_extension_list_types(const GType **types, gint *count)
{
    *types = NULL;
    *count = 0;
}
