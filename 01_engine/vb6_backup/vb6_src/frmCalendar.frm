VERSION 5.00
Object = "{6A515BA3-EADD-11D5-B89C-0050DA912BCB}#1.0#0"; "PLabel.ocx"
Object = "{1AA0737F-0909-4E9F-B46F-A5692DC6E036}#1.0#0"; "PButton.ocx"
Begin VB.Form frmCalendar 
   BorderStyle     =   1  '´ÜÀÏ °íÁ¤
   Caption         =   "¸¸¼¼·Â Ver1.0.0"
   ClientHeight    =   6105
   ClientLeft      =   45
   ClientTop       =   330
   ClientWidth     =   11310
   LinkTopic       =   "Form1"
   MaxButton       =   0   'False
   MinButton       =   0   'False
   Picture         =   "frmCalendar.frx":0000
   ScaleHeight     =   6105
   ScaleWidth      =   11310
   StartUpPosition =   3  'Windows ±âº»°ª
   Begin PLABELLib.PLabel lblSunDay 
      Height          =   375
      Left            =   120
      TabIndex        =   253
      Top             =   0
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "¾ç ·Â"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16744576
      FoColor         =   16777215
   End
   Begin PBUTTONLib.PButton butShowSaju 
      Height          =   495
      Left            =   9960
      TabIndex        =   252
      Top             =   120
      Width           =   1215
      _Version        =   65536
      _ExtentX        =   2143
      _ExtentY        =   873
      _StockProps     =   70
      Caption         =   "»çÁÖ¿ø±¹"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PLABELLib.PLabel PLabel2 
      Height          =   255
      Index           =   0
      Left            =   6960
      TabIndex        =   246
      Top             =   2640
      Width           =   1935
      _Version        =   65536
      _ExtentX        =   3413
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "ÀÌ¹ø´Þ ÀýÀÔ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.01
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   8421504
      FoColor         =   16777215
   End
   Begin VB.OptionButton optSex 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      Caption         =   "¿©ÀÚ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   255
      Index           =   1
      Left            =   3000
      TabIndex        =   236
      Top             =   840
      Width           =   735
   End
   Begin VB.OptionButton optSex 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      Caption         =   "³²ÀÚ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   255
      Index           =   0
      Left            =   1920
      TabIndex        =   235
      Top             =   840
      Value           =   -1  'True
      Width           =   735
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   0
      Left            =   120
      TabIndex        =   228
      Top             =   1320
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "ÀÏ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   11.99
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16761087
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0C0&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   41
      Left            =   5880
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   223
      Top             =   5280
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   41
         Left            =   20
         TabIndex        =   227
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   41
         Left            =   20
         TabIndex        =   226
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   41
         Left            =   480
         TabIndex        =   225
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   240
         Index           =   41
         Left            =   600
         TabIndex        =   224
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFFFFF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   40
      Left            =   4920
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   218
      Top             =   5280
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   40
         Left            =   20
         TabIndex        =   222
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   40
         Left            =   20
         TabIndex        =   221
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   40
         Left            =   480
         TabIndex        =   220
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   40
         Left            =   600
         TabIndex        =   219
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   39
      Left            =   3960
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   213
      Top             =   5280
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   39
         Left            =   20
         TabIndex        =   217
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   39
         Left            =   20
         TabIndex        =   216
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   39
         Left            =   480
         TabIndex        =   215
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   39
         Left            =   600
         TabIndex        =   214
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   38
      Left            =   3000
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   208
      Top             =   5280
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   38
         Left            =   20
         TabIndex        =   212
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   38
         Left            =   20
         TabIndex        =   211
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   38
         Left            =   480
         TabIndex        =   210
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   38
         Left            =   600
         TabIndex        =   209
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   37
      Left            =   2040
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   203
      Top             =   5280
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   37
         Left            =   20
         TabIndex        =   207
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   37
         Left            =   20
         TabIndex        =   206
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   37
         Left            =   480
         TabIndex        =   205
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   37
         Left            =   600
         TabIndex        =   204
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   36
      Left            =   1080
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   198
      Top             =   5280
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   36
         Left            =   20
         TabIndex        =   202
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   36
         Left            =   20
         TabIndex        =   201
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   36
         Left            =   480
         TabIndex        =   200
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   36
         Left            =   600
         TabIndex        =   199
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0FF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   35
      Left            =   120
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   193
      Top             =   5280
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   35
         Left            =   20
         TabIndex        =   197
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   35
         Left            =   20
         TabIndex        =   196
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   35
         Left            =   480
         TabIndex        =   195
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H000000FF&
         Height          =   240
         Index           =   35
         Left            =   600
         TabIndex        =   194
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0C0&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   34
      Left            =   5880
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   188
      Top             =   4560
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   34
         Left            =   20
         TabIndex        =   192
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   34
         Left            =   20
         TabIndex        =   191
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   34
         Left            =   480
         TabIndex        =   190
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   240
         Index           =   34
         Left            =   600
         TabIndex        =   189
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFFFFF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   33
      Left            =   4920
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   183
      Top             =   4560
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   33
         Left            =   20
         TabIndex        =   187
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   33
         Left            =   20
         TabIndex        =   186
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   33
         Left            =   480
         TabIndex        =   185
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   33
         Left            =   600
         TabIndex        =   184
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   32
      Left            =   3960
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   178
      Top             =   4560
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   32
         Left            =   20
         TabIndex        =   182
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   32
         Left            =   20
         TabIndex        =   181
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   32
         Left            =   480
         TabIndex        =   180
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   32
         Left            =   600
         TabIndex        =   179
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   31
      Left            =   3000
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   173
      Top             =   4560
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   31
         Left            =   20
         TabIndex        =   177
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   31
         Left            =   20
         TabIndex        =   176
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   31
         Left            =   480
         TabIndex        =   175
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   31
         Left            =   600
         TabIndex        =   174
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   30
      Left            =   2040
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   168
      Top             =   4560
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   30
         Left            =   20
         TabIndex        =   172
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   30
         Left            =   20
         TabIndex        =   171
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   30
         Left            =   480
         TabIndex        =   170
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   30
         Left            =   600
         TabIndex        =   169
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   29
      Left            =   1080
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   163
      Top             =   4560
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   29
         Left            =   20
         TabIndex        =   167
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   29
         Left            =   20
         TabIndex        =   166
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   29
         Left            =   480
         TabIndex        =   165
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   29
         Left            =   600
         TabIndex        =   164
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0FF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   28
      Left            =   120
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   158
      Top             =   4560
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   28
         Left            =   20
         TabIndex        =   162
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   28
         Left            =   20
         TabIndex        =   161
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   28
         Left            =   480
         TabIndex        =   160
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H000000FF&
         Height          =   240
         Index           =   28
         Left            =   600
         TabIndex        =   159
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0C0&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   27
      Left            =   5880
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   153
      Top             =   3840
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   27
         Left            =   20
         TabIndex        =   157
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   27
         Left            =   20
         TabIndex        =   156
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   27
         Left            =   480
         TabIndex        =   155
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   240
         Index           =   27
         Left            =   600
         TabIndex        =   154
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFFFFF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   26
      Left            =   4920
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   148
      Top             =   3840
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   26
         Left            =   20
         TabIndex        =   152
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   26
         Left            =   20
         TabIndex        =   151
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   26
         Left            =   480
         TabIndex        =   150
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   26
         Left            =   600
         TabIndex        =   149
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   25
      Left            =   3960
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   143
      Top             =   3840
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   25
         Left            =   20
         TabIndex        =   147
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   25
         Left            =   20
         TabIndex        =   146
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   25
         Left            =   480
         TabIndex        =   145
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   25
         Left            =   600
         TabIndex        =   144
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   24
      Left            =   3000
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   138
      Top             =   3840
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   24
         Left            =   20
         TabIndex        =   142
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   24
         Left            =   20
         TabIndex        =   141
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   24
         Left            =   480
         TabIndex        =   140
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   24
         Left            =   600
         TabIndex        =   139
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   23
      Left            =   2040
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   133
      Top             =   3840
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   23
         Left            =   20
         TabIndex        =   137
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   23
         Left            =   20
         TabIndex        =   136
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   23
         Left            =   480
         TabIndex        =   135
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   23
         Left            =   600
         TabIndex        =   134
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   22
      Left            =   1080
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   128
      Top             =   3840
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   22
         Left            =   20
         TabIndex        =   132
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   22
         Left            =   20
         TabIndex        =   131
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   22
         Left            =   480
         TabIndex        =   130
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   22
         Left            =   600
         TabIndex        =   129
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0FF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   21
      Left            =   120
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   123
      Top             =   3840
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   21
         Left            =   20
         TabIndex        =   127
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   21
         Left            =   20
         TabIndex        =   126
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   21
         Left            =   480
         TabIndex        =   125
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H000000FF&
         Height          =   240
         Index           =   21
         Left            =   600
         TabIndex        =   124
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0C0&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   20
      Left            =   5880
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   118
      Top             =   3120
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   20
         Left            =   20
         TabIndex        =   122
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   20
         Left            =   20
         TabIndex        =   121
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   20
         Left            =   480
         TabIndex        =   120
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   240
         Index           =   20
         Left            =   600
         TabIndex        =   119
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFFFFF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   19
      Left            =   4920
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   113
      Top             =   3120
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   19
         Left            =   20
         TabIndex        =   117
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   19
         Left            =   20
         TabIndex        =   116
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   19
         Left            =   480
         TabIndex        =   115
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   19
         Left            =   600
         TabIndex        =   114
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   18
      Left            =   3960
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   108
      Top             =   3120
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   18
         Left            =   20
         TabIndex        =   112
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   18
         Left            =   20
         TabIndex        =   111
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   18
         Left            =   480
         TabIndex        =   110
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   18
         Left            =   600
         TabIndex        =   109
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H0080FF80&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   17
      Left            =   3000
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   103
      Top             =   3120
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   17
         Left            =   20
         TabIndex        =   107
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   17
         Left            =   20
         TabIndex        =   106
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   17
         Left            =   480
         TabIndex        =   105
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   17
         Left            =   585
         TabIndex        =   104
         Top             =   75
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   16
      Left            =   2040
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   98
      Top             =   3120
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   16
         Left            =   20
         TabIndex        =   102
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   16
         Left            =   20
         TabIndex        =   101
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   16
         Left            =   480
         TabIndex        =   100
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   16
         Left            =   600
         TabIndex        =   99
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   15
      Left            =   1080
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   93
      Top             =   3120
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   15
         Left            =   20
         TabIndex        =   97
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   15
         Left            =   20
         TabIndex        =   96
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   15
         Left            =   480
         TabIndex        =   95
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   15
         Left            =   600
         TabIndex        =   94
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0FF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   14
      Left            =   120
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   88
      Top             =   3120
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   14
         Left            =   20
         TabIndex        =   92
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   14
         Left            =   20
         TabIndex        =   91
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   14
         Left            =   480
         TabIndex        =   90
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H000000FF&
         Height          =   240
         Index           =   14
         Left            =   600
         TabIndex        =   89
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0C0&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   13
      Left            =   5880
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   83
      Top             =   2400
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00FF0000&
         Height          =   165
         Index           =   13
         Left            =   20
         TabIndex        =   87
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   13
         Left            =   20
         TabIndex        =   86
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   13
         Left            =   480
         TabIndex        =   85
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   240
         Index           =   13
         Left            =   600
         TabIndex        =   84
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFFFFF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   12
      Left            =   4920
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   78
      Top             =   2400
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   12
         Left            =   20
         TabIndex        =   82
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   12
         Left            =   20
         TabIndex        =   81
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   12
         Left            =   480
         TabIndex        =   80
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   12
         Left            =   600
         TabIndex        =   79
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   11
      Left            =   3960
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   73
      Top             =   2400
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   11
         Left            =   20
         TabIndex        =   77
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   11
         Left            =   20
         TabIndex        =   76
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   11
         Left            =   480
         TabIndex        =   75
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   11
         Left            =   600
         TabIndex        =   74
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   10
      Left            =   3000
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   68
      Top             =   2400
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   10
         Left            =   20
         TabIndex        =   72
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   10
         Left            =   20
         TabIndex        =   71
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   10
         Left            =   480
         TabIndex        =   70
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   10
         Left            =   600
         TabIndex        =   69
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   9
      Left            =   2040
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   63
      Top             =   2400
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   9
         Left            =   20
         TabIndex        =   67
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   9
         Left            =   20
         TabIndex        =   66
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   9
         Left            =   480
         TabIndex        =   65
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   9
         Left            =   600
         TabIndex        =   64
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   8
      Left            =   1080
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   58
      Top             =   2400
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   8
         Left            =   20
         TabIndex        =   62
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   8
         Left            =   20
         TabIndex        =   61
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   8
         Left            =   480
         TabIndex        =   60
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   8
         Left            =   600
         TabIndex        =   59
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0FF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   7
      Left            =   120
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   53
      Top             =   2400
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   7
         Left            =   20
         TabIndex        =   57
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   7
         Left            =   20
         TabIndex        =   56
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   7
         Left            =   480
         TabIndex        =   55
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H000000FF&
         Height          =   240
         Index           =   7
         Left            =   600
         TabIndex        =   54
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0C0&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   6
      Left            =   5880
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   48
      Top             =   1680
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   6
         Left            =   20
         TabIndex        =   52
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   6
         Left            =   20
         TabIndex        =   51
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   6
         Left            =   480
         TabIndex        =   50
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   240
         Index           =   6
         Left            =   600
         TabIndex        =   49
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFFFFF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   5
      Left            =   4920
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   43
      Top             =   1680
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   5
         Left            =   20
         TabIndex        =   47
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   5
         Left            =   20
         TabIndex        =   46
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   5
         Left            =   480
         TabIndex        =   45
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   5
         Left            =   600
         TabIndex        =   44
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   4
      Left            =   3960
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   38
      Top             =   1680
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   4
         Left            =   20
         TabIndex        =   42
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   4
         Left            =   20
         TabIndex        =   41
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   4
         Left            =   480
         TabIndex        =   40
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   4
         Left            =   600
         TabIndex        =   39
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   3
      Left            =   3000
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   33
      Top             =   1680
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   3
         Left            =   20
         TabIndex        =   37
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   3
         Left            =   20
         TabIndex        =   36
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   3
         Left            =   480
         TabIndex        =   35
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   3
         Left            =   600
         TabIndex        =   34
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   2
      Left            =   2040
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   28
      Top             =   1680
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   2
         Left            =   20
         TabIndex        =   32
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   2
         Left            =   20
         TabIndex        =   31
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   2
         Left            =   480
         TabIndex        =   30
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   2
         Left            =   600
         TabIndex        =   29
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H80000005&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   1
      Left            =   1080
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   23
      Top             =   1680
      Width           =   975
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   240
         Index           =   1
         Left            =   600
         TabIndex        =   27
         Top             =   80
         Width           =   135
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   1
         Left            =   480
         TabIndex        =   26
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   1
         Left            =   20
         TabIndex        =   25
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   1
         Left            =   20
         TabIndex        =   24
         Top             =   80
         Width           =   330
      End
   End
   Begin VB.PictureBox picDay 
      Appearance      =   0  'Æò¸é
      BackColor       =   &H00FFC0FF&
      ForeColor       =   &H80000008&
      Height          =   735
      Index           =   0
      Left            =   120
      ScaleHeight     =   705
      ScaleWidth      =   945
      TabIndex        =   18
      Top             =   1680
      Width           =   975
      Begin VB.Label lbl24 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "ÀÔÃá"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H00C00000&
         Height          =   165
         Index           =   0
         Left            =   20
         TabIndex        =   22
         Top             =   80
         Width           =   330
      End
      Begin VB.Label lblTDay 
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "Ë£í­"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   0
         Left            =   20
         TabIndex        =   21
         Top             =   240
         Width           =   330
      End
      Begin VB.Label lblSDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "11 ¸Á"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   8.25
            Charset         =   129
            Weight          =   400
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H80000008&
         Height          =   165
         Index           =   0
         Left            =   480
         TabIndex        =   20
         Top             =   480
         Width           =   405
      End
      Begin VB.Label lblBDay 
         Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
         Appearance      =   0  'Æò¸é
         AutoSize        =   -1  'True
         BackColor       =   &H80000005&
         BackStyle       =   0  'Åõ¸í
         Caption         =   "1"
         BeginProperty Font 
            Name            =   "±¼¸²"
            Size            =   12
            Charset         =   129
            Weight          =   700
            Underline       =   0   'False
            Italic          =   0   'False
            Strikethrough   =   0   'False
         EndProperty
         ForeColor       =   &H000000FF&
         Height          =   240
         Index           =   0
         Left            =   600
         TabIndex        =   19
         Top             =   80
         Width           =   135
      End
   End
   Begin VB.TextBox txtTime 
      Alignment       =   2  '°¡¿îµ¥ ¸ÂÃã
      Appearance      =   0  'Æò¸é
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   405
      Left            =   6360
      TabIndex        =   14
      Text            =   "00:30~01:30 ÀÚ½Ã"
      Top             =   195
      Width           =   2535
   End
   Begin VB.TextBox txtDay 
      Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
      Appearance      =   0  'Æò¸é
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   14.25
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   405
      Left            =   4920
      TabIndex        =   10
      Text            =   "5"
      Top             =   195
      Width           =   495
   End
   Begin VB.TextBox txtMonth 
      Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
      Appearance      =   0  'Æò¸é
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   14.25
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   405
      Left            =   3360
      TabIndex        =   6
      Text            =   "4"
      Top             =   195
      Width           =   495
   End
   Begin PBUTTONLib.PButton butIncrease 
      Height          =   255
      Index           =   0
      Left            =   2040
      TabIndex        =   2
      Top             =   120
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "+10"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin VB.TextBox txtYear 
      Alignment       =   1  '¿À¸¥ÂÊ ¸ÂÃã
      Appearance      =   0  'Æò¸é
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   14.25
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   405
      Left            =   1200
      TabIndex        =   0
      Text            =   "1974"
      Top             =   195
      Width           =   735
   End
   Begin PBUTTONLib.PButton butIncrease 
      Height          =   255
      Index           =   1
      Left            =   2400
      TabIndex        =   3
      Top             =   120
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "+1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butDecrease 
      Height          =   255
      Index           =   0
      Left            =   2040
      TabIndex        =   4
      Top             =   360
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "-10"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butDecrease 
      Height          =   255
      Index           =   1
      Left            =   2400
      TabIndex        =   5
      Top             =   360
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "-1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butIncrease 
      Height          =   255
      Index           =   2
      Left            =   3960
      TabIndex        =   7
      Top             =   120
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "+1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butDecrease 
      Height          =   255
      Index           =   2
      Left            =   3960
      TabIndex        =   8
      Top             =   360
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "-1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butIncrease 
      Height          =   255
      Index           =   3
      Left            =   5520
      TabIndex        =   11
      Top             =   165
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "+1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butDecrease 
      Height          =   255
      Index           =   3
      Left            =   5520
      TabIndex        =   12
      Top             =   405
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "-1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butIncrease 
      Height          =   255
      Index           =   4
      Left            =   9000
      TabIndex        =   15
      Top             =   120
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "+1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butDecrease 
      Height          =   255
      Index           =   4
      Left            =   9000
      TabIndex        =   16
      Top             =   360
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "-1"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   1
      Left            =   1080
      TabIndex        =   229
      Top             =   1320
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "¿ù"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   11.99
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   2
      Left            =   2040
      TabIndex        =   230
      Top             =   1320
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "È­"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   11.99
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   3
      Left            =   3000
      TabIndex        =   231
      Top             =   1320
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "¼ö"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   11.99
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   4
      Left            =   3960
      TabIndex        =   232
      Top             =   1320
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "¸ñ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   11.99
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   5
      Left            =   4920
      TabIndex        =   233
      Top             =   1320
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "±Ý"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   11.99
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   6
      Left            =   5880
      TabIndex        =   234
      Top             =   1320
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "Åä"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   11.99
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel PLabel2 
      Height          =   255
      Index           =   1
      Left            =   6960
      TabIndex        =   247
      Top             =   3195
      Width           =   1935
      _Version        =   65536
      _ExtentX        =   3413
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "ÀÌ¹ø´Þ Áß±â"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.01
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   8421504
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel2 
      Height          =   255
      Index           =   2
      Left            =   6960
      TabIndex        =   248
      Top             =   3765
      Width           =   1935
      _Version        =   65536
      _ExtentX        =   3413
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "´ÙÀ½´Þ ÀýÀÔ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.01
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   8421504
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel2 
      Height          =   255
      Index           =   3
      Left            =   6960
      TabIndex        =   249
      Top             =   4320
      Width           =   1935
      _Version        =   65536
      _ExtentX        =   3413
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "ÀÌ¹ø´Þ ÇÕ»èÀÏ½Ã"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.01
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   8421504
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel2 
      Height          =   255
      Index           =   4
      Left            =   6960
      TabIndex        =   250
      Top             =   4875
      Width           =   1935
      _Version        =   65536
      _ExtentX        =   3413
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "ÀÌ¹ø´Þ   ¸ÁÀÏ½Ã"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.01
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   8421504
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel2 
      Height          =   255
      Index           =   5
      Left            =   6960
      TabIndex        =   251
      Top             =   5430
      Width           =   1935
      _Version        =   65536
      _ExtentX        =   3413
      _ExtentY        =   450
      _StockProps     =   70
      Caption         =   "´ÙÀ½´Þ ÇÕ»èÀÏ½Ã"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.01
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   8421504
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblMoonDay 
      Height          =   375
      Left            =   120
      TabIndex        =   254
      Top             =   360
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "À½ ·Â"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYunDal 
      Height          =   375
      Left            =   120
      TabIndex        =   255
      Top             =   720
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "À± ´Þ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PBUTTONLib.PButton butshowDay 
      Height          =   495
      Left            =   5640
      TabIndex        =   256
      Top             =   720
      Width           =   1215
      _Version        =   65536
      _ExtentX        =   2143
      _ExtentY        =   873
      _StockProps     =   70
      Caption         =   "´Þ·Â º¸±â"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butSelectDay 
      Height          =   375
      Left            =   6960
      TabIndex        =   257
      Top             =   1320
      Width           =   1815
      _Version        =   65536
      _ExtentX        =   3201
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "¼±ÅÃ ³¯Â¥ ÀÌµ¿"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin PBUTTONLib.PButton butInform 
      Height          =   495
      Left            =   9990
      TabIndex        =   258
      Top             =   720
      Width           =   1215
      _Version        =   65536
      _ExtentX        =   2143
      _ExtentY        =   873
      _StockProps     =   70
      Caption         =   "¾È ³»"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin VB.Label lblData 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "¾ç·Â  2008³â  2¿ù 7ÀÏ  12½Ã 29ºÐ  ÀÏ½Ä -10.62"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   180
      Index           =   5
      Left            =   6960
      TabIndex        =   245
      Top             =   5760
      Width           =   4230
   End
   Begin VB.Label lblData 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "¾ç·Â  2008³â  1¿ù 22ÀÏ  22½Ã 15ºÐ  -27.32"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   180
      Index           =   4
      Left            =   6960
      TabIndex        =   244
      Top             =   5190
      Width           =   3870
   End
   Begin VB.Label lblData 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "¾ç·Â  2008³â  1¿ù 8ÀÏ  20½Ã 38ºÐ  -42.39"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   180
      Index           =   3
      Left            =   6960
      TabIndex        =   243
      Top             =   4635
      Width           =   3765
   End
   Begin VB.Label lblData 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "ÀÔÃá ¾ç·Â  2008³â  2¿ù 4ÀÏ  19½Ã 56ºÐ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   180
      Index           =   2
      Left            =   6960
      TabIndex        =   242
      Top             =   4080
      Width           =   3480
   End
   Begin VB.Label lblData 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "´ëÇÑ ¾ç·Â  2008³â  1¿ù 21ÀÏ  1½Ã 40ºÐ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   180
      Index           =   1
      Left            =   6960
      TabIndex        =   241
      Top             =   3510
      Width           =   3480
   End
   Begin VB.Label lblData 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "¼ÒÇÑ ¾ç·Â 2008³â 1¿ù 6ÀÏ 8½Ã 20ºÐ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   180
      Index           =   0
      Left            =   6960
      TabIndex        =   240
      Top             =   2955
      Width           =   3150
   End
   Begin VB.Label lblganjiDate 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "¹«ÀÚ³â  °èÃà¿ù  °èÀ¯ÀÏ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   11.25
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   225
      Left            =   6960
      TabIndex        =   239
      Top             =   2325
      Width           =   2520
   End
   Begin VB.Label lblSDayinfo 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "À½·Â  2007³â  12¿ù 27ÀÏ  ´ë¿ù Æò´Þ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H00FF0000&
      Height          =   195
      Left            =   6960
      TabIndex        =   238
      Top             =   2040
      Width           =   3450
   End
   Begin VB.Label lblBDayinfo 
      Appearance      =   0  'Æò¸é
      AutoSize        =   -1  'True
      BackColor       =   &H80000005&
      BackStyle       =   0  'Åõ¸í
      Caption         =   "¾ç·Â  2007³â  2¿ù 12ÀÏ  ÀÏ¿äÀÏ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      ForeColor       =   &H80000008&
      Height          =   195
      Left            =   6960
      TabIndex        =   237
      Top             =   1800
      Width           =   3045
   End
   Begin VB.Label Label1 
      AutoSize        =   -1  'True
      BackStyle       =   0  'Åõ¸í
      Caption         =   "½Ã"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   15.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   315
      Index           =   3
      Left            =   9480
      TabIndex        =   17
      Top             =   240
      Width           =   330
   End
   Begin VB.Label Label1 
      AutoSize        =   -1  'True
      BackStyle       =   0  'Åõ¸í
      Caption         =   "ÀÏ"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   15.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   315
      Index           =   2
      Left            =   6000
      TabIndex        =   13
      Top             =   240
      Width           =   330
   End
   Begin VB.Label Label1 
      AutoSize        =   -1  'True
      BackStyle       =   0  'Åõ¸í
      Caption         =   "¿ù"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   15.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   315
      Index           =   1
      Left            =   4440
      TabIndex        =   9
      Top             =   240
      Width           =   330
   End
   Begin VB.Label Label1 
      AutoSize        =   -1  'True
      BackStyle       =   0  'Åõ¸í
      Caption         =   "³â"
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   15.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   315
      Index           =   0
      Left            =   2880
      TabIndex        =   1
      Top             =   240
      Width           =   330
   End
End
Attribute VB_Name = "frmCalendar"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = True
Attribute VB_Exposed = False
Option Explicit
Dim strTime(12) As String
Dim curTime As Integer
Dim mFirstDay As Integer
Dim mEndDay As Integer

Dim curGan(3) As Integer
Dim curJi(3) As Integer
Dim bSunOrMoon As Boolean
Dim bYunDal As Boolean

Dim mYear As Integer
Dim mMonth As Integer
Dim mDay As Integer
Dim mShowDay As Boolean

Private Sub butDecrease_Click(Index As Integer)
    Dim nCnt As Integer
    

    Select Case Index
        Case 0
            nCnt = Val(txtYear.Text) - 10
            txtYear.Text = nCnt
        Case 1
            nCnt = Val(txtYear.Text) - 1
            txtYear.Text = nCnt
        Case 2
            nCnt = Val(txtMonth.Text) - 1
            If nCnt < 1 Then
                txtYear.Text = Val(txtYear.Text) - 1
                nCnt = 12
            End If
            txtMonth.Text = nCnt
        Case 3
            nCnt = Val(txtDay.Text) - 1
            If nCnt < 1 Then
                nCnt = Val(lblBDay(mEndDay).Caption)
            End If
            txtDay.Text = nCnt
        Case 4
            curTime = curTime - 1
            If curTime <= -1 Then curTime = 11
            txtTime.Text = strTime(curTime)
    End Select
End Sub

Private Sub butIncrease_Click(Index As Integer)
Dim nCnt As Integer
Dim feday As Integer
    Select Case Index
        Case 0
            nCnt = Val(txtYear.Text) + 10
            txtYear.Text = nCnt
        Case 1
            nCnt = Val(txtYear.Text) + 1
            txtYear.Text = nCnt
        Case 2
            nCnt = Val(txtMonth.Text) + 1
            If nCnt > 12 Then
                txtYear.Text = Val(txtYear.Text) + 1
                nCnt = 1
            End If
            txtMonth.Text = nCnt
        Case 3
            nCnt = Val(txtDay.Text) + 1
            feday = CInt(lblBDay(mEndDay).Caption)
            If nCnt > feday Then
                nCnt = 1
            End If
            txtDay.Text = nCnt
            
        Case 4
            curTime = curTime + 1
            If curTime >= 12 Then curTime = 0
            txtTime.Text = strTime(curTime)
    End Select
End Sub

Private Sub butInform_Click()
    MsgBox "ÀÌ ¸¸¼¼·ÂÀº µ¨ÆÄÀÌ·Î ÀÛ¼ºµÈ ÄÚµå¸¦ ºñÁê¾ó º£ÀÌÁ÷ ÄÚµå·Î º¯È¯ ÇÏ¿´½À´Ï´Ù.." & vbLf _
           & "ÁøÂ¥¸¸¼¼·Â V0.93- ¾È³» " & vbLf & "À¯È¿±â°£ : -10,000³â~10,000³â(ÀÌ¸¸³â)" & vbLf _
           & "±×·¹°í¸®¿À·Â,ÅÂÀ½ÅÂ¾ç·Â,ÀÏÁø,24Àý±â,ÇÕ»è½Ã°£,28¼ö,ÀÏ½Ä,¿ù½Ä Ç¥½Ã" & vbLf _
           & "ÆÁ : ³¯Â¥Ä­ÀÇ ºó°÷À» ´©¸£¸é ±×³¯ÀÇ ÀÚ¼¼ÇÑ »çÇ×ÀÌ ³ª¿É´Ï´Ù.", vbInformation, "ÁøÂ¥ ¸¸¼¼·Â ¾È³»"
           
    '    st := 'ÁøÂ¥¸¸¼¼·Â V0.93- ¾È³»' + #13+#13;
'    st := st + 'À¯È¿±â°£ : -10,000³â~10,000³â(ÀÌ¸¸³â)' + #13;
'    st := st + '±×·¹°í¸®¿À·Â,ÅÂÀ½ÅÂ¾ç·Â,ÀÏÁø,24Àý±â,ÇÕ»è½Ã°£,28¼ö,ÀÏ½Ä,¿ù½Ä Ç¥½Ã'+#13+#13;
'
'    st := st + 'ÆÁ : ³¯Â¥Ä­ÀÇ ºó°÷À» ´©¸£¸é ±×³¯ÀÇ ÀÚ¼¼ÇÑ »çÇ×ÀÌ ³ª¿É´Ï´Ù.'+#13+#13;
'    st := st + '¸¸¼¼·Â È¨ÆäÀÌÁö : http://user.chollian.net/~kohyc/calendar'+#13;
'    st := st + '              Email : kohyc@chollian.net';
'    //msgcode:=messagedlg(st ,mtinformation,[mbok],0)
'    messagedlg(st ,mtinformation,[mbok],0)
End Sub

Private Sub butSelectDay_Click()
      Call SelectDayShow(True)
End Sub

Private Sub butshowDay_Click()
      
      If Not mShowDay Then
        Me.Height = 6480
        Call SelectDayShow(True)
      Else
        Me.Height = 1650
      End If
      mShowDay = Not mShowDay
End Sub

Sub SelectDayShow(ByVal bTrue As Boolean)
      butshowDay.Enabled = False
      butShowSaju.Enabled = False
      butSelectDay.Enabled = False
      
      If bSunOrMoon Then
            mYear = CInt(txtYear.Text)
            mMonth = CInt(txtMonth.Text)
            mDay = CInt(txtDay.Text)
      Else
            Call lunartosolar(CInt(txtYear.Text), CInt(txtMonth.Text), CInt(txtDay.Text), bYunDal, mYear, mMonth, mDay)
      End If
      If bTrue Then
            Call chNewDay(mYear, mMonth)
            Call SelectDay(mDay)
      Else
            Call DetailInform(mDay)
      End If
      butshowDay.Enabled = True
      butShowSaju.Enabled = True
      butSelectDay.Enabled = True
End Sub

Private Sub butShowSaju_Click()
    Dim i As Integer
    Call SelectDayShow(False)
    
    frmSaju.mBaseGan_Y = curGan(0)
    frmSaju.mBaseGan_M = curGan(1)
    frmSaju.mBaseGan_D = curGan(2)
    
    frmSaju.mBaseJi_Y = curJi(0)
    frmSaju.mBaseJi_M = curJi(1)
    frmSaju.mBaseJi_D = curJi(2)
    
    frmSaju.mBaseTime = curTime
    If optSex(0).Value Then
        frmSaju.mSex = True
    Else: frmSaju.mSex = False
    End If
    
    frmSaju.mBicDate = lblBDayinfo.Caption
    frmSaju.mSDate = lblSDayinfo.Caption
    frmSaju.mInDate = lblData(0).Caption
    frmSaju.mOutDate = lblData(2).Caption
    
    Unload Me
    frmSaju.Show 0, frmMain
    frmSaju.ShowData
    
    
End Sub

Private Sub Form_Load()
    'Call FormCreate(CInt(txtYear.Text), CInt(txtMonth.Text))
    strTime(0) = "23:30 ~ 1:30 í­ãÁ"
    strTime(1) = "1:30 ~ 3:30 õäãÁ"
    strTime(2) = "3:30 ~ 5:30 ìÙãÁ"
    strTime(3) = "5:30 ~ 7:30 ÙÖãÁ"
    strTime(4) = "7:30 ~ 9:30 òããÁ"
    strTime(5) = "9:30 ~ 11:30 ÞÓãÁ"
    strTime(6) = "11:30 ~ 13:30 çíãÁ"
    strTime(7) = "13:30 ~ 15:30 Ú±ãÁ"
    strTime(8) = "15:30 ~ 17:30 ãéãÁ"
    strTime(9) = "17:30 ~ 19:30 ë·ãÁ"
    strTime(10) = "19:30 ~ 21:30 âùãÁ"
    strTime(11) = "21:30 ~ 23:30 ú¤ãÁ"
    curTime = 0
    
    Me.Height = 1650
    bSunOrMoon = True
    bYunDal = False
    Call lblSunDay_Click
    
    txtTime.Text = strTime(curTime)
    mShowDay = False
  '  Call chNewDay(CInt(txtYear.Text), CInt(txtMonth.Text))
End Sub

Private Sub SelectDay(ByVal sDay As Integer)
'    Dim mCnt As Integer
'    Dim p As Integer
'
'    If bSunOrMoon Then
'       mCnt = (sday - 1) + mFirstDay
'       If mCnt < mFirstDay Then Exit Sub
'       If mCnt > mEndDay Then Exit Sub
'    Else
'      p = InStr(lblSDay(sNo).Caption, "¸Á")
'      If p <> 0 Then
'            txtDay.Text = Val(Mid(lblSDay(sNo).Caption, 1, p - 1))
'      Else
'            txtDay.Text = Val(lblSDay(sNo).Caption)
'      End If
'    End If
'
'    mDay = Val(txtDay.Text)
'
'
'
'
'
'
'    If mCnt < 0 Or mCnt > 41 Then Exit Sub
'
'    Call DetailInform(mCnt)
End Sub

Private Sub chNewDay(ByVal syear As Integer, ByVal smonth As Integer)
  Dim i, J, f1 As Integer
  Dim faDay, fd As Integer
  Dim k, l, m As Integer
  'present : tdatetime ;
  Dim present  As Date
  Dim year As Integer, month As Integer, day As Integer, hour As Integer, min As Integer, sec As Integer, msec As Integer
  'pyear,pmonth,pday,phour,pmin,psec,pmsec : word;
  Dim pyear As String, pmonth As String, pday As String, phour As String, pmin As String, psec As String, pmsec As String

  Dim y1 As Integer, ym As Integer, y2 As Integer, lyear As Integer, ingiyear As Integer, midyear As Integer, outgiyear As Integer
'  mo1,d1,h1,mi1 : smallint ;
'  mom,dm,hm,mim : smallint ;
'  mo2,d2,h2,mi2 : smallint ;
  Dim mo1 As Integer, d1 As Integer, h1 As Integer, mi1 As Integer
  Dim mom As Integer, dm As Integer, hm As Integer, mim As Integer
  Dim mo2 As Integer, d2 As Integer, h2 As Integer, mi2 As Integer

  'lmonth,lday:smallint;
  Dim lmonth As Integer, lday As Integer
  Dim lmoonyun As Boolean, largemonth As Boolean
  Dim st  As String
  Dim so24  As Integer
  'so24year,so24month,so24day,so24hour:shortint;
  Dim so24year As Integer, so24month As Integer, so24day As Integer, so24hour As Integer
  'largenumber:shortint;
  Dim largenumber  As Integer
  Dim lnp  As Boolean
  Dim inginame As Integer, ingimonth As Integer, ingiday As Integer, ingihour As Integer, ingimin As Integer
  Dim midname As Integer, midmonth As Integer, midday As Integer, midhour As Integer, midmin As Integer
  Dim outginame As Integer, outgimonth As Integer, outgiday As Integer, outgihour As Integer, outgimin As Integer

  For i = 0 To picDay.UBound
      lblSDay(i).Visible = False
      lblBDay(i).Visible = False
      lblTDay(i).Visible = False
      lbl24(i).Visible = False
      picDay(i).Visible = False
      picDay(i).BackColor = vbWhite
      lblSDay(i).Caption = "XX"
      lblBDay(i).Caption = "XX"
      lblTDay(i).Caption = "XX"
      lbl24(i).Caption = "XX"
  Next i
      
      
  present = Now
  
'  Call decodedate(present, pyear, pmonth, pday)
'  Call ecodetime(present, phour, pmin, psec, pmsec)
      
  year = syear
  month = smonth
'  year = Format(present, "yyyy")
'  month = Format(present, "mm")
  day = mDay  '  Val(txtDay.Text)
  'day = Format(present, "dd")
  hour = Format(present, "hh")
 ' min = Format(present, "hhmm")
  'min = Mid(min, 3, Len(min))
  min = 1
  sec = Format(present, "ss")
  msec = Format(present, "ms")
    
    
  Call solortolunar(year, month, 1, lyear, lmonth, lday, lmoonyun, largemonth)
  Call getlunarfirst(year, month, 1, y1, mo1, d1, h1, mi1, ym, mom, dm, hm, mim, y2, mo2, d2, h2, mi2)
  Call sydtoso24yd(year, month, 1, 1, 0, so24, so24year, so24month, so24day, so24hour)
  Call SolortoSo24(year, month, 20, 1, 0, inginame, ingiyear, ingimonth, ingiday, ingihour, ingimin, _
                  midname, midyear, midmonth, midday, midhour, midmin, outginame, outgiyear, outgimonth, outgiday, outgihour, outgimin)
    
    

  faDay = getweekday(year, month, 1)   '- 1 '+ 1
  fd = 0
  m = 0
  
  For i = 0 To 5
    For J = 0 To 6
        m = m + 1
       If (J = faDay) Then
          fd = 1
          faDay = 8
       End If
       
       If fd <> 0 Then
            picDay(m - 1).Visible = True
            lblSDay(m - 1).Visible = True
            lblBDay(m - 1).Visible = True
            lblTDay(m - 1).Visible = True
            lbl24(m - 1).Visible = True
       End If
        
        
        If m <> 42 Then
          For f1 = 0 To 3
              If fd = 0 Then Exit For
              
              Select Case f1
                Case 0 ' ¾ç·Â ³¯Â¥
                    lblBDay(m - 1).Caption = fd
                    If fd = 1 Then mFirstDay = m - 1
                    If fd = day Then
                        Call DetailInform(m - 1)
                        picDay(m - 1).BackColor = vbGreen
                    End If
                Case 1  'À½·Â ³¯Â¥
                    If fd = d2 Then
                        '¾ç·Â ³¯Â¥ ³Ê¾î À½·Â ³¯Â¥ ¾ò¾î¿Â´Ù.
                        lyear = 0: lmonth = 0: lday = 0
                        y1 = 0: mo1 = 0: d1 = 0: h1 = 0: mi1 = 0
                        ym = 0: mom = 0: dm = 0: hm = 0: mim = 0
                        y2 = 0: mo2 = 0: d2 = 0: h2 = 0: mi2 = 0
                        Call solortolunar(year, month, fd, lyear, lmonth, lday, lmoonyun, largemonth)
                        Call getlunarfirst(year, month, fd, y1, mo1, d1, h1, mi1, ym, mom, dm, hm, mim, y2, mo2, d2, h2, mi2)
                    End If
                    
                   
                    
                    If (lday = 1) Or (fd = 1) Then
                      If lmoonyun Then
                         lblSDay(m - 1).Caption = "À±" & lmonth & "." & lday
                      Else
                          lblSDay(m - 1).Caption = lmonth & "." & lday
                      End If
                    Else
                        lblSDay(m - 1).Caption = lday
                    End If
                    
                    If fd = dm Then
                      lblSDay(m - 1).Caption = lblSDay(m - 1).Caption & " ¸Á"
                    End If
                    
                    lday = lday + 1
                    

                    
                Case 2 'À°½Ê °©ÀÚ
                
                    If fd = 1 Then Call sydtoso24yd(year, month, fd, 1, 0, so24, so24year, so24month, so24day, so24hour)
    
                    If fd <> 0 Then
                      lblTDay(m - 1).Caption = ganji(so24day)
                      so24day = so24day + 1
                      If so24day = 60 Then so24day = 0
                    End If
                    
                Case 3 '24 Àý±â
                    'caption := '' ;
                    lbl24(m - 1).Caption = ""
                    '24Àý±â Ç¥½Ã
                    If (fd = ingiday) Then lbl24(m - 1).Caption = Monthst(inginame)
                    If (fd = midday) Then lbl24(m - 1).Caption = Monthst(midname)
'                    If (fd = outgiday) Then lbl24(m - 1).Caption = Monthst(outginame)
                
                End Select

           Next f1
        End If

            
        If fd <> 0 Then fd = fd + 1
        mo2 = month + 1
        y2 = year
        If mo2 = 13 Then
          y2 = year + 1
          mo2 = 1
        End If
        Call getdatebymin(200, y2, mo2, 1, 0, 0, y1, mo1, d1, h1, mi1)
        If fd = d1 Then mEndDay = m
        If fd > d1 Then fd = 0
    Next J
 
  Next i
  y2 = y2
'  premonth = month

End Sub



Private Sub FormCreate(ByVal syear As Integer, ByVal smonth As Integer)
  Dim i, J, f1 As Integer
  Dim faDay, fd As Integer
  Dim k, l, m As Integer
  'present : tdatetime ;
  Dim present  As Date
  Dim year As Integer, month As Integer, day As Integer, hour As Integer, min As Integer, sec As Integer, msec As Integer
  'pyear,pmonth,pday,phour,pmin,psec,pmsec : word;
  Dim pyear As String, pmonth As String, pday As String, phour As String, pmin As String, psec As String, pmsec As String

  Dim y1 As Integer, ym As Integer, y2 As Integer, lyear As Integer, ingiyear As Integer, midyear As Integer, outgiyear As Integer
'  mo1,d1,h1,mi1 : smallint ;
'  mom,dm,hm,mim : smallint ;
'  mo2,d2,h2,mi2 : smallint ;
  Dim mo1 As Integer, d1 As Integer, h1 As Integer, mi1 As Integer
  Dim mom As Integer, dm As Integer, hm As Integer, mim As Integer
  Dim mo2 As Integer, d2 As Integer, h2 As Integer, mi2 As Integer

  'lmonth,lday:smallint;
  Dim lmonth As Integer, lday As Integer
  Dim lmoonyun As Boolean, largemonth As Boolean
  Dim st  As String
  Dim so24  As Integer
  'so24year,so24month,so24day,so24hour:shortint;
  Dim so24year As Integer, so24month As Integer, so24day As Integer, so24hour As Integer
  'largenumber:shortint;
  Dim largenumber  As Integer
  Dim lnp  As Boolean
  Dim inginame As Integer, ingimonth As Integer, ingiday As Integer, ingihour As Integer, ingimin As Integer
  Dim midname As Integer, midmonth As Integer, midday As Integer, midhour As Integer, midmin As Integer
  Dim outginame As Integer, outgimonth As Integer, outgiday As Integer, outgihour As Integer, outgimin As Integer

  For i = 0 To picDay.UBound
      lblSDay(i).Visible = False
      lblBDay(i).Visible = False
      lblTDay(i).Visible = False
      lbl24(i).Visible = False
      picDay(i).Visible = False
      picDay(i).BackColor = vbWhite
      lblSDay(i).Caption = "XX"
      lblBDay(i).Caption = "XX"
      lblTDay(i).Caption = "XX"
      lbl24(i).Caption = "XX"
  Next i
      
      
  present = Now
  
'  Call decodedate(present, pyear, pmonth, pday)
'  Call ecodetime(present, phour, pmin, psec, pmsec)
      
   year = syear
   month = smonth
'  year = Format(present, "yyyy")
'  month = Format(present, "mm")
  day = Format(present, "dd")
  hour = Format(present, "hh")
 ' min = Format(present, "hhmm")
  'min = Mid(min, 3, Len(min))
  min = 1
  sec = Format(present, "ss")
  msec = Format(present, "ms")


  faDay = getweekday(year, month, 1)   '- 1 '+ 1
  fd = 0
  m = 0
  
  For i = 0 To 5
    For J = 0 To 6
        m = m + 1
       If (J = faDay) Then
          fd = 1
          faDay = 8
       End If
       
       If fd <> 0 Then
            picDay(m - 1).Visible = True
            lblSDay(m - 1).Visible = True
            lblBDay(m - 1).Visible = True
            lblTDay(m - 1).Visible = True
            lbl24(m - 1).Visible = True
       End If
        
        
        If m <> 42 Then
          For f1 = 0 To 3
              If fd = 0 Then Exit For
              
              Select Case f1
                Case 0 ' ¾ç·Â ³¯Â¥
                    lblBDay(m - 1).Caption = fd
                
                Case 1  'À½·Â ³¯Â¥
                    '¾ç·Â ³¯Â¥ ³Ê¾î À½·Â ³¯Â¥ ¾ò¾î¿Â´Ù.
                    lyear = 0: lmonth = 0: lday = 0
                    Call solortolunar(year, month, fd, lyear, lmonth, lday, lmoonyun, largemonth)
                    
                    If (lday = 1) Or (fd = 1) Then
                      If lmoonyun Then
                         lblSDay(m - 1).Caption = "À±" & lmonth & "." & lday
                      Else
                          lblSDay(m - 1).Caption = lmonth & "." & lday
                      End If
                    Else
                      lblSDay(m - 1).Caption = lday
                    End If
                    
                  '  If lday = 1 Then
                        y1 = 0: mo1 = 0: d1 = 0: h1 = 0: mi1 = 0
                        ym = 0: mom = 0: dm = 0: hm = 0: mim = 0
                        y2 = 0: mo2 = 0: d2 = 0: h2 = 0: mi2 = 0
                       Call getlunarfirst(year, month, fd, _
                                    y1, mo1, d1, h1, mi1, _
                                    ym, mom, dm, hm, mim, _
                                    y2, mo2, d2, h2, mi2)
    
                   ' End If
                    If fd = dm Then
                      lblSDay(m - 1).Caption = lblSDay(m - 1).Caption & " ¸Á"
                    End If
                    
                Case 2 'À°½Ê °©ÀÚ
                
                    If fd = 1 Then Call sydtoso24yd(year, month, fd, 1, 0, so24, so24year, so24month, so24day, so24hour)
    
                    If fd <> 0 Then
                      lblTDay(m - 1).Caption = ganji(so24day)
                      so24day = so24day + 1
                      If so24day = 60 Then so24day = 0
                    End If
                    
                Case 3 '24 Àý±â
                    Call SolortoSo24(year, month, fd, 1, 0, _
                                inginame, ingiyear, ingimonth, ingiday, ingihour, ingimin, _
                                midname, midyear, midmonth, midday, midhour, midmin, _
                                outginame, outgiyear, outgimonth, outgiday, outgihour, outgimin)
                        
                    'caption := '' ;
                    lbl24(m - 1).Caption = ""
                    '24Àý±â Ç¥½Ã
                    If (ingimonth = month) And (fd = ingiday) Then lbl24(m - 1).Caption = Monthst(inginame)
                    If (midmonth = month) And (fd = midday) Then lbl24(m - 1).Caption = Monthst(midname)
                    If (outgimonth = month) And (fd = outgiday) Then lbl24(m - 1).Caption = Monthst(outginame)
                
                End Select

           Next f1
        'Else
        End If

        If fd <> 0 Then fd = fd + 1
        mo2 = month + 1
        y2 = year
        If mo2 = 13 Then
          y2 = year + 1
          mo2 = 1
        End If
        Call getdatebymin(200, y2, mo2, 1, 0, 0, y1, mo1, d1, h1, mi1)
        If fd > d1 Then fd = 0
        'End If
    Next J
 
  Next i
  y2 = y2
'  premonth = month

End Sub

'Private Sub cmdYear_Click(Index As Integer)
'Dim mYear As Integer
'      mYear = Val(Text1.Text)
'      If Index = 0 Then
'            mYear = mYear + 1
'      Else
'            mYear = mYear - 1
'      End If
'      Text1.Text = mYear
'
'      Call FormCreate(CInt(Text1.Text), CInt(comMoth.ListIndex) + 1)
'End Sub
'

'Private Sub comMoth_LostFocus()
'      Call FormCreate(CInt(Text1.Text), CInt(comMoth.ListIndex) + 1)
'End Sub

'Private Sub Form_Load()
'
'Dim i As Integer
'Dim ms
'    For i = 0 To 11
'        comMoth.AddItem i + 1
'    Next i
'
'    MonthArray = Array(0, 21355, 42843, 64498, 86335, 108366, 130578, 152958, _
'               175471, 198077, 220728, 243370, 265955, 288432, 310767, 332928, _
'               354903, 376685, 398290, 419736, 441060, 462295, 483493, 504693, 525949)
'
'
'    Monthst = Array("ÀÔÃá", "¿ì¼ö", "°æÄ¨", "ÃáºÐ", "Ã»¸í", "°î¿ì", _
'          "ÀÔÇÏ", "¼Ò¸¸", "¸ÁÁ¾", "ÇÏÁö", "¼Ò¼­", "´ë¼­", _
'          "ÀÔÃß", "Ã³¼­", "¹é·Î", "ÃßºÐ", "ÇÑ·Î", "»ó°­", _
'          "ÀÔµ¿", "¼Ò¼³", "´ë¼³", "µ¿Áö", "¼ÒÇÑ", "´ëÇÑ", "ÀÔÃá")
'    gan = Array("Ë£", "ëà", "Ü°", "ïË", "Ùæ", "Ðù", "ÌÒ", "ãô", "ìó", "Í¤")
'    ji = Array("í­", "õä", "ìÙ", "ÙÖ", "òã", "ÞÓ", "çí", "Ú±", "ãé", "ë·", "âù", "ú¤")
'    ganji = Array("Ë£í­", "ëàõä", "Ü°ìÙ", "ïËÙÖ", "Ùæòã", _
'       "ÐùÞÓ", "ÌÒçí", "ãôÚ±", "ìóãé", "Í¤ë·", _
'       "Ë£âù", "ëàú¤", "Ü°í­", "ïËõä", "ÙæìÙ", _
'       "ÐùÙÖ", "ÌÒòã", "ãôÞÓ", "ìóçí", "Í¤Ú±", _
'       "Ë£ãé", "ëàë·", "Ü°âù", "ïËú¤", "Ùæí­", _
'       "Ðùõä", "ÌÒìÙ", "ãôÙÖ", "ìóòã", "Í¤ÞÓ", _
'       "Ë£çí", "ëàÚ±", "Ü°ãé", "ïËë·", "Ùæâù", _
'       "Ðùú¤", "ÌÒí­", "ãôõä", "ìóìÙ", "Í¤ÙÖ", _
'       "Ë£òã", "ëàÞÓ", "Ü°çí", "ïËÚ±", "Ùæãé", _
'       "Ðùë·", "ÌÒâù", "ãôú¤", "ìóí­", "Í¤õä", _
'       "Ë£ìÙ", "ëàÙÖ", "Ü°òã", "ïËÞÓ", "Ùæçí", _
'       "ÐùÚ±", "ÌÒãé", "ãôë·", "ìóâù", "Í¤ú¤")
'
'    WeekDay = Array("ÀÏ¿äÀÏ", "¿ù¿äÀÏ", "È­¿äÀÏ", "¼ö¿äÀÏ", "¸ñ¿äÀÏ", "±Ý¿äÀÏ", "Åä¿äÀÏ")
'
'    s28day = Array("ÊÇ", "ùñ", "Àú", "Û®", "ãý", "Ú­", "Ñ¹", _
'             "Ôà", "éÚ", "åü", "úÈ", "êË", "ãø", "Ûú", _
'             "Ð¥", "´©", "êÖ", "ÙÛ", "ù´", "ÀÚ", "ß³", _
'             "ïÌ", "Ð¡", "ê÷", "àø", "íå", "ìÏ", "Áø")
'
'     Text1.Text = Format(Now, "yyyy")
'    ms = CInt(Format(Now, "mm"))
'    comMoth.ListIndex = ms - 1
'
'
'
'
'End Sub
'
'Private Sub Text1_LostFocus()
'Call FormCreate(CInt(Text1.Text), CInt(comMoth.ListIndex) + 1)
'End Sub
'
Sub SelectDayClick(ByVal sNo As Integer)
'    Dim p As Integer
'    If bSunOrMoon Then
'       txtDay.Text = lblBDay(sNo).Caption
'    Else
'      p = InStr(lblSDay(sNo).Caption, "¸Á")
'      If p <> 0 Then
'            txtDay.Text = Val(Mid(lblSDay(sNo).Caption, 1, p - 1))
'      Else
'            txtDay.Text = Val(lblSDay(sNo).Caption)
'      End If
'    End If
'
'    mDay = Val(txtDay.Text)
    
    Call DetailInform(sNo)
End Sub

Private Sub lbl24_Click(Index As Integer)
   Dim sDay As Integer
   
   sDay = Val(lblBDay(Index).Caption)
   Call DetailInform(sDay)
   'SelectDay Index
End Sub

Private Sub lblBDay_Click(Index As Integer)
   Dim sDay As Integer
   
   sDay = Val(lblBDay(Index).Caption)
   Call DetailInform(sDay)
   'SelectDay Index
End Sub

Private Sub lblMoonDay_Click()
      lblSunDay.BkColor = &H404040
      lblMoonDay.BkColor = &HFF8080
      lblYunDal.BkColor = &H404040
      lblYunDal.Enabled = True
      bSunOrMoon = False
End Sub

Private Sub lblSDay_Click(Index As Integer)
    Dim sDay As Integer
   
   sDay = Val(lblBDay(Index).Caption)
   Call DetailInform(sDay)
   'SelectDay Index
End Sub

Private Sub lblSunDay_Click()
      lblSunDay.BkColor = &HFF8080
      lblMoonDay.BkColor = &H404040
      lblYunDal.BkColor = &H404040
      lblYunDal.Enabled = False
      bSunOrMoon = True
End Sub

Private Sub lblTDay_Click(Index As Integer)
   Dim sDay As Integer
   
   sDay = Val(lblBDay(Index).Caption)
   Call DetailInform(sDay)
   ' SelectDay Index
End Sub

Private Sub lblYunDal_Click()
      bYunDal = Not bYunDal
      
      lblYunDal.BkColor = IIf(bYunDal, &HFF8080, &H404040)
End Sub


Private Sub picDay_Click(Index As Integer)
   Dim sDay As Integer
   
   sDay = Val(lblBDay(Index).Caption)
   Call DetailInform(sDay)
   'SelectDay Index
End Sub

Private Sub DetailInform(ByVal sNo As Integer)
'//  msgcode : word ;
  Dim year As Integer
  Dim month, day As Integer
  Dim wd   As Integer ': int64 ;
  Dim lyear As Integer
  Dim lmonth As Integer
  Dim lday As Integer
  Dim lmoonyun As Boolean
  Dim largemonth As Boolean
  Dim so24 As Integer
  Dim so24year As Integer
  Dim so24month As Integer
  Dim so24day As Integer
  Dim so24hour As Integer   ':shortint;
  Dim ingiyear As Integer
  Dim midyear As Integer
  Dim outgiyear As Integer
  Dim year1 As Integer
  Dim yearm As Integer
  Dim year2 As Integer

  Dim inginame As Integer
  Dim ingimonth As Integer
  Dim ingiday As Integer
  Dim ingihour As Integer
  Dim ingimin As Integer ' smallint;
  Dim midname As Integer
  Dim midmonth As Integer
  Dim midday As Integer
  Dim midhour As Integer
  Dim midmin As Integer  '  smallint;
  Dim outginame As Integer
  Dim outgimonth As Integer
  Dim outgiday As Integer
  Dim outgihour As Integer
  Dim outgimin As Integer ' smallint;
  Dim month1 As Integer
  Dim day1 As Integer
  Dim hour1 As Integer
  Dim min1 As Integer ':smallint;
  Dim monthm As Integer
  Dim daym As Integer
  Dim hourm As Integer
  Dim minm As Integer  ':smallint;
  Dim month2 As Integer
  Dim day2 As Integer
  Dim hour2 As Integer
  Dim min2 As Integer ':smallint;
  Dim st As String ': string ;
  Dim i As Integer
  
'  st := (sender as tpanel).hint ;
  If sNo <> 42 Then
    '//year := strtoint(copy(st,1,5));      { 8±ÛÀÚ°¡ ¾ÈµÇ°Å³ª À½¼ö ÀÏ¶§ ¿¡·¯ ÀÖÀ½ }
    '//month := strtoint(copy(st,6,2));
    '//day := strtoint(copy(st,8,2));
    For i = 0 To picDay.UBound
      picDay(i).Enabled = False
      picDay(i).BackColor = vbWhite
      If sNo = Val(lblBDay(i).Caption) And picDay(i).Visible Then picDay(i).BackColor = vbGreen
    Next i
    
    
    
    year = mYear   'CInt(txtYear.Text) '           :=strtoint(Copy(st,1,pos('y',st)-1));
    month = mMonth   'CInt(txtMonth.Text)   '  :=strtoint(Copy(st,pos('y',st)+1,2));
    day = sNo   'CInt(lblBDay(sNo).Caption) '   :=strtoint(Copy(st,pos('y',st)+3,2));


    wd = getweekday(year, month, day)
    
    Call solortolunar(year, month, day, lyear, lmonth, lday, lmoonyun, largemonth)
    
    Call sydtoso24yd(year, month, day, 23, 25, so24, so24year, so24month, so24day, so24hour)
    
    Call SolortoSo24(year, month, day, 23, 25, inginame, ingiyear, ingimonth, ingiday, ingihour, ingimin, _
                midname, midyear, midmonth, midday, midhour, midmin, outginame, outgiyear, outgimonth, outgiday, outgihour, outgimin)

    'st := 'ÁøÂ¥¸¸¼¼·Â V0.93-'+#13+#13;
    lblBDayinfo.Caption = "¾ç·Â " & year & "³â " & month & "¿ù " & day & "ÀÏ " & WeekDay(wd) & "  " & s28day(get28sday(year, month, day))
    st = "À½·Â " & lyear & "³â " & lmonth & "¿ù " & lday & "ÀÏ  "
    If largemonth Then
        st = st & " ´ë¿ù"
    Else: st = st & " ¼Ò¿ù"
    End If
    If lmoonyun Then
        lblSDayinfo.Caption = st & " À±´Þ"
    Else: lblSDayinfo.Caption = st & " Æò´Þ"
    End If
        
    CurrentGanJi ganji(so24year), 0
    CurrentGanJi ganji(so24month), 1
    
    CurrentGanJi ganji(so24day), 2
        
    lblganjiDate.Caption = ganji(so24year) & "³â " & ganji(so24month) & "¿ù " & ganji(so24day) & "ÀÏ"
   
    lblData(0).Caption = Monthst(inginame) & " ¾ç·Â" & ingiyear & "³â " & ingimonth & "¿ù " & ingiday & "ÀÏ " & ingihour & "½Ã " & ingimin & "ºÐ"
    lblData(1).Caption = Monthst(midname) & " ¾ç·Â" & midyear & "³â " & midmonth & "¿ù " & midday & "ÀÏ " & midhour & "½Ã " & midmin & "ºÐ"
    lblData(2).Caption = Monthst(outginame) & " ¾ç·Â" & outgiyear & "³â " & outgimonth & "¿ù " & outgiday & "ÀÏ " & outgihour & "½Ã " & outgimin & "ºÐ"
    
    
    Call getlunarfirst(year, month, day, _
                  year1, month1, day1, hour1, min1, _
                  yearm, monthm, daym, hourm, minm, _
                  year2, month2, day2, hour2, min2)
                  
                  
    lblData(3).Caption = " ¾ç·Â" & year1 & "³â " & month1 & "¿ù " & day1 & "ÀÏ " & hour1 & "½Ã " & min1 & "ºÐ"
    lblData(4).Caption = " ¾ç·Â" & yearm & "³â " & monthm & "¿ù " & daym & "ÀÏ " & hourm & "½Ã " & minm & "ºÐ"
    lblData(5).Caption = " ¾ç·Â" & year2 & "³â " & month2 & "¿ù " & day2 & "ÀÏ " & hour2 & "½Ã " & min2 & "ºÐ"
  

'    st := st + #13 + 'ÀÌ¹ø´Þ    ¸ÁÀÏ½Ã : ¾ç·Â ' + inttostr(yearm)+'³â '+inttostr(monthm)+'¿ù '+inttostr(daym)+'ÀÏ ';
'    st := st + inttostr(hourm)+'½Ã '+ inttostr(minm)+'ºÐ ' ;
'
'    st := st + #13 + '´ÙÀ½´Þ ÇÕ»èÀÏ½Ã : ¾ç·Â ' + inttostr(year2)+'³â '+inttostr(month2)+'¿ù '+inttostr(day2)+'ÀÏ ';
'    st := st + inttostr(hour2)+'½Ã '+ inttostr(min2)+'ºÐ '  ;

   '// msgcode:=messagedlg(st ,mtinformation,[mbok],0)
  ' messagedlg(st ,mtinformation,[mbok],0)

  End If
  
  For i = 0 To picDay.UBound
      picDay(i).Enabled = True
  Next i
'  Else
'  begin
'    st := 'ÁøÂ¥¸¸¼¼·Â V0.93- ¾È³»' + #13+#13;
'    st := st + 'À¯È¿±â°£ : -10,000³â~10,000³â(ÀÌ¸¸³â)' + #13;
'    st := st + '±×·¹°í¸®¿À·Â,ÅÂÀ½ÅÂ¾ç·Â,ÀÏÁø,24Àý±â,ÇÕ»è½Ã°£,28¼ö,ÀÏ½Ä,¿ù½Ä Ç¥½Ã'+#13+#13;
'
'    st := st + 'ÆÁ : ³¯Â¥Ä­ÀÇ ºó°÷À» ´©¸£¸é ±×³¯ÀÇ ÀÚ¼¼ÇÑ »çÇ×ÀÌ ³ª¿É´Ï´Ù.'+#13+#13;
'    st := st + '¸¸¼¼·Â È¨ÆäÀÌÁö : http://user.chollian.net/~kohyc/calendar'+#13;
'    st := st + '              Email : kohyc@chollian.net';
'    //msgcode:=messagedlg(st ,mtinformation,[mbok],0)
'    messagedlg(st ,mtinformation,[mbok],0)
'  End

End Sub

Private Sub CurrentGanJi(ByVal sganji As String, ByVal sNo As Integer)
    Dim str As String
    Dim i As Integer
    
    str = Mid(sganji, 1, 1)
    
    For i = 0 To 9
        If str = gan(i) Then
            curGan(sNo) = i
            Exit For
        End If
    Next
    
    str = Mid(sganji, 2, 1)
    
    For i = 0 To 11
        If str = ji(i) Then
            curJi(sNo) = i
            Exit For
        End If
    Next
    
End Sub
Private Sub txtDay_Change()
    SelectDay CInt(txtDay.Text)
End Sub

Private Sub txtMonth_Change()
  '  Call chNewDay(CInt(txtYear.Text), CInt(txtMonth.Text))
End Sub

Private Sub txtYear_Change()
'    Call chNewDay(CInt(txtYear.Text), CInt(txtMonth.Text))
End Sub
