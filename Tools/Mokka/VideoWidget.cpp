/* 
 * The Biomechanical ToolKit
 * Copyright (c) 2009-2013, Arnaud Barré
 * All rights reserved.
 * 
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 
 *     * Redistributions of source code must retain the above
 *       copyright notice, this list of conditions and the following
 *       disclaimer.
 *     * Redistributions in binary form must reproduce the above
 *       copyright notice, this list of conditions and the following
 *       disclaimer in the documentation and/or other materials
 *       provided with the distribution.
 *     * Neither the name(s) of the copyright holders nor the names
 *       of its contributors may be used to endorse or promote products
 *       derived from this software without specific prior written
 *       permission.
 * 
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
 * "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
 * LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
 * FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
 * COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
 * INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
 * BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
 * LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
 * CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
 * LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
 * ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
 * POSSIBILITY OF SUCH DAMAGE.
 */

#include "VideoWidget.h"
#include "Acquisition.h"
#include "UserDefined.h"
#include "LoggerMessage.h"

#include <QTreeWidget>
#include <QTreeWidgetItem>
#include <QPainter>
#include <QPaintEvent>
#include <QMessageBox>
#include <QApplication>
#include <QMimeData>
#include <QDragEnterEvent>
#include <QUrl>
#include <QVideoSink>
#include <QVideoFrame>

VideoWidget::VideoWidget(QWidget* parent)
: QWidget(parent), mp_CurrentFrameFunctor()
{
  // Member(s)
  this->mp_Acquisition = 0;
  this->mp_Delays = 0;
  this->m_VideoId = -1;
  this->m_VideoVisible = false;
  this->mp_Player = new QMediaPlayer(this);
  this->mp_Sink = new QVideoSink(this);
  this->mp_Player->setVideoSink(this->mp_Sink);
  // Drag and drop
  this->setAcceptDrops(true);
  
  // UI
  // - Background color
  QPalette p(this->palette());
  p.setColor(QPalette::Window, Qt::black);
  this->setAutoFillBackground(true);
  this->setPalette(p);
  
  connect(this->mp_Player, &QMediaPlayer::mediaStatusChanged, this, &VideoWidget::checkMediaStatus);
  connect(this->mp_Player, &QMediaPlayer::errorOccurred, this, &VideoWidget::displayError);
  connect(this->mp_Sink, &QVideoSink::videoFrameChanged, this, &VideoWidget::updateFrame);
};

void VideoWidget::start()
{};

void VideoWidget::stop()
{};

void VideoWidget::render()
{
  if (this->m_VideoVisible && (this->mp_Acquisition != 0) && (this->mp_Delays != 0) && this->mp_CurrentFrameFunctor)
  {
    qint64 pos = static_cast<qint64>(static_cast<double>((*this->mp_CurrentFrameFunctor)() - 1) / this->mp_Acquisition->pointFrequency() * 1000.0) - this->mp_Delays->operator[](this->m_VideoId);
    if (pos >= 0)
      this->mp_Player->setPosition(pos); // The player is paused: the sink receives the frame at this position.
  }
};

void VideoWidget::show(bool s)
{
  if (!s) // Hidden
  {
    if (this->hasMedia())
      this->clearMedia();
    this->setVideoVisible(false);
  }
};

void VideoWidget::copy(VideoWidget* source)
{
  this->mp_Acquisition = source->mp_Acquisition;
  this->mp_Delays = source->mp_Delays;
  this->mp_CurrentFrameFunctor = source->mp_CurrentFrameFunctor;
};

void VideoWidget::dragEnterEvent(QDragEnterEvent* event)
{
  event->ignore();
  if (event->mimeData()->hasFormat("application/x-qabstractitemmodeldatalist"))
  {
    QTreeWidget* treeWidget = qobject_cast<QTreeWidget*>(event->source());
    if (treeWidget)
    {
      QList<QTreeWidgetItem*> selectedItems = treeWidget->selectedItems();
      for (QList<QTreeWidgetItem*>::const_iterator it = selectedItems.begin() ; it != selectedItems.end() ; ++it)
      {
        if ((*it)->type() != VideoType)
          return;
      }
      this->setVideoVisible(false);
      event->setDropAction(Qt::CopyAction); // To have the cross (+) symbol
      event->accept();
    }
  }
  this->QWidget::dragEnterEvent(event);
};

void VideoWidget::dragLeaveEvent(QDragLeaveEvent* event)
{
  if (this->hasMedia())
    this->setVideoVisible(true);
  this->QWidget::dragLeaveEvent(event);
}

void VideoWidget::dropEvent(QDropEvent* event)
{
  event->setDropAction(Qt::IgnoreAction); // Only to know which Video IDs were dropped.
  event->accept();
  QTreeWidget* treeWidget = qobject_cast<QTreeWidget*>(event->source());
  if ((treeWidget == 0) || treeWidget->selectedItems().isEmpty())
    return;
  QTreeWidgetItem* video = treeWidget->selectedItems().at(0);
  int id = video->data(0,VideoId).toInt();
  QString videoFilePath = this->mp_Acquisition->videoPath(id) + "/" + this->mp_Acquisition->videoFilename(id);
  if (this->hasMedia() && (this->mp_Player->source().toLocalFile().compare(videoFilePath) == 0)) // same file?
    this->setVideoVisible(true);
  else if (this->mp_Acquisition->videoPath(id).isEmpty())
  {
    LOG_ERROR("Error when loading the video file: File not found.");
    QMessageBox error(QMessageBox::Warning, "Video player", "Error when loading the video.", QMessageBox::Ok , this);
#ifdef Q_OS_MAC
    error.setWindowFlags(Qt::Sheet);
    error.setWindowModality(Qt::WindowModal);
#endif
    error.setInformativeText("<nobr>Video(s) must be in the same folder than the acquisition.</nobr>");
    error.exec();
  }
  else
  {
    LOG_INFO("Loading video from file: " + this->mp_Acquisition->videoFilename(id));
    this->clearMedia(); // Reset the internal state of the player
    this->m_VideoId = id; // Must be set before the loading of the video (the loading is asynchronous).
    QApplication::setOverrideCursor(Qt::WaitCursor);
    this->mp_Player->setSource(QUrl::fromLocalFile(videoFilePath));
    QApplication::restoreOverrideCursor();
  }
  this->QWidget::dropEvent(event);
};

void VideoWidget::paintEvent(QPaintEvent* event)
{
  QPainter painter(this);
  if (!this->m_VideoVisible)
  {
    // Title
    QString str = "Drop video";
    painter.setRenderHint(QPainter::Antialiasing);
    painter.setPen(Qt::lightGray);
    QFont f = this->font();
    f.setPointSize(32);
    painter.setFont(f);
    QRect rect = painter.fontMetrics().boundingRect(str);
    QPoint center = this->rect().center();
    painter.drawText(center - rect.center() - QPoint(0, rect.height()/2), str);
    // informative text
    str = "from acquisition explorer";
    f.setPointSize(14);
    painter.setFont(f);
    QRect rect2 = painter.fontMetrics().boundingRect(str);
    painter.drawText(center - rect2.center() + QPoint(0, rect2.height()), str);
    // Box
    painter.setPen(QPen(Qt::lightGray, 1.75, Qt::DashLine));
    qreal side = static_cast<qreal>(qMin(this->width() / 2, this->height() / 2));
    side = qMax(side, rect.width() + 30.0); // 15 px on each side
    painter.drawRoundedRect(QRectF(center - QPointF(side, side) / 2.0, QSizeF(side, side)), 25.0, 25.0);
  }
  else if (!this->m_Frame.isNull())
  {
    // Keep the aspect ratio of the video and center it.
    painter.setRenderHint(QPainter::SmoothPixmapTransform);
    QSize s = this->m_Frame.size().scaled(this->size(), Qt::KeepAspectRatio);
    QRect target(QPoint((this->width() - s.width()) / 2, (this->height() - s.height()) / 2), s);
    painter.drawImage(target, this->m_Frame);
  }
  Q_UNUSED(event);
};

void VideoWidget::setVideoVisible(bool v)
{
  this->m_VideoVisible = v;
  this->update();
};

bool VideoWidget::hasMedia() const
{
  return !this->mp_Player->source().isEmpty();
};

void VideoWidget::clearMedia()
{
  this->mp_Player->stop();
  this->mp_Player->setSource(QUrl());
  this->m_Frame = QImage();
};

void VideoWidget::updateFrame(const QVideoFrame& frame)
{
  if (!frame.isValid())
    return;
  this->m_Frame = frame.toImage();
  if (this->m_VideoVisible)
    this->update();
};

void VideoWidget::checkMediaStatus(QMediaPlayer::MediaStatus status)
{
  if ((status == QMediaPlayer::LoadedMedia) && this->hasMedia())
  {
    this->setVideoVisible(true);
    this->mp_Player->pause(); // The player is driven frame by frame by Mokka.
    this->render();
  }
};

void VideoWidget::displayError(QMediaPlayer::Error error, const QString& errorString)
{
  if ((error == QMediaPlayer::NoError) || !this->hasMedia())
    return;
  QMessageBox msg(QMessageBox::Warning, "Video player", "Error when loading the video.", QMessageBox::Ok , this);
#ifdef Q_OS_MAC
  msg.setWindowFlags(Qt::Sheet);
  msg.setWindowModality(Qt::WindowModal);
#endif
  LOG_ERROR("Error when loading the video file: " + errorString);
  msg.setInformativeText("<nobr>" + errorString.toHtmlEscaped() + "</nobr>");
  msg.exec();
  this->m_VideoId = -1;
  this->clearMedia(); // Reset the player
  this->setVideoVisible(false);
};
