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


#ifndef LoggerMessage_h
#define LoggerMessage_h

#define LOGGER_EXTERNAL_MESSAGE_ID "b5t5k5"

#include <QString>
#include <QtGlobal>
#include <cstdarg>

// Qt 6: qDebug(), qWarning() and qCritical() are macros, so it is not possible to take their address.
// These functions have the old signature and send the message to the Qt message handler.
#define MOKKA_DEFINE_LOG_FUNCTION(name, method) \
  inline void name(const char* format, ...) \
  { \
    va_list ap; \
    va_start(ap, format); \
    QString str = QString::vasprintf(format, ap); \
    va_end(ap); \
    QMessageLogger().method("%s", qUtf8Printable(str)); \
  }
MOKKA_DEFINE_LOG_FUNCTION(mokkaLogDebug, debug)
MOKKA_DEFINE_LOG_FUNCTION(mokkaLogWarning, warning)
MOKKA_DEFINE_LOG_FUNCTION(mokkaLogCritical, critical)
#undef MOKKA_DEFINE_LOG_FUNCTION

inline void sengLogMessage(void (*sender)(const char * str, ...), const QString& msg)
{
  (*sender)("%s%s", LOGGER_EXTERNAL_MESSAGE_ID, qPrintable(msg));
};

inline void sengLogMessage(void (*sender)(const char * str, ...), const char* msg)
{
  (*sender)("%s%s", LOGGER_EXTERNAL_MESSAGE_ID, msg);
};

#define LOG_INFO(msg) \
  sengLogMessage(&mokkaLogDebug, msg)
 
#define LOG_WARNING(msg) \
  sengLogMessage(&mokkaLogWarning, msg)
  
#define LOG_ERROR(msg) \
  sengLogMessage(&mokkaLogCritical, msg)

#endif // LoggerMessage_h