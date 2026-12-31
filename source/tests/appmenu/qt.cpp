#include <QApplication>
#include <QLabel>
#include <QMainWindow>
#include <QMenuBar>

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    QMainWindow w;
    w.setWindowTitle("Qt menu probe");
    auto status = new QLabel("Waiting for Qt action");
    status->setAlignment(Qt::AlignCenter);
    w.setCentralWidget(status);
    auto menu = w.menuBar()->addMenu("&Project");
    menu->addAction("Test action", QKeySequence("Ctrl+J"), [status]{ status->setText("Qt action invoked"); });
    w.menuBar()->addMenu("&Tools")->addAction("Inspect");
    w.resize(420,160);
    w.show();
    return app.exec();
}
