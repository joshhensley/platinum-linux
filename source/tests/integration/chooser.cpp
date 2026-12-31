#include <QApplication>
#include <QFileDialog>
#include <QStyleFactory>
#include <QStyle>
#include <QTimer>
#include <iostream>

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    if (argc != 2) return 2;
    std::cout << "Qt " << qVersion() << " style " << app.style()->metaObject()->className() << " sheet=" << !app.styleSheet().isEmpty()
              << " plugins " << QStyleFactory::keys().join(",").toStdString() << std::endl;
    QFileDialog dialog(nullptr, "Open Document", "/home/test/Documents");
    dialog.setOption(QFileDialog::DontUseNativeDialog);
    dialog.setFileMode(QFileDialog::ExistingFile);
    dialog.selectFile("Notes.txt");
    dialog.resize(680,400);
    QTimer::singleShot(12000,&dialog,&QDialog::reject);
    int result = dialog.exec();
    std::cout << "result " << result << std::endl;
    if (QString(argv[1]) == "open")
        return result == QDialog::Accepted && dialog.selectedFiles().first() == "/home/test/Documents/Notes.txt" ? 0 : 1;
    return result == QDialog::Rejected ? 0 : 1;
}
