' Usage: cscript //nologo docx2pdf.vbs jobs.tsv
' UTF-16 TSV: source<TAB>destination. Generate with slide_notes.py --list-docx.
Option Explicit
Dim fso, word, jobs, fields, ok, bad
If WScript.Arguments.Count <> 1 Then
    WScript.Echo "Usage: cscript //nologo docx2pdf.vbs jobs.tsv"
    WScript.Quit 2
End If
If WScript.Arguments(0) = "--help" Then
    WScript.Echo "Usage: cscript //nologo docx2pdf.vbs jobs.tsv"
    WScript.Quit 0
End If
Set fso = CreateObject("Scripting.FileSystemObject")
Set jobs = fso.OpenTextFile(WScript.Arguments(0), 1, False, -1)
Set word = CreateObject("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
word.AutomationSecurity = 3
ok = 0
bad = 0
Do Until jobs.AtEndOfStream
    fields = Split(jobs.ReadLine, vbTab)
    If UBound(fields) <> 1 Then
        bad = bad + 1
    ElseIf Convert(fields(0), fields(1)) Then
        ok = ok + 1
    Else
        bad = bad + 1
    End If
Loop
jobs.Close
word.Quit 0
WScript.Echo "ok " & ok & " loi " & bad
If bad > 0 Then WScript.Quit 1

Function Convert(source, target)
    Dim doc
    Convert = True
    If fso.FileExists(target) Then Exit Function
    Convert = False
    On Error Resume Next
    Set doc = word.Documents.Open(source, False, True, False)
    If Err.Number = 0 Then
        doc.ExportAsFixedFormat target, 17
        Convert = (Err.Number = 0)
        doc.Close 0
    End If
    On Error GoTo 0
End Function
