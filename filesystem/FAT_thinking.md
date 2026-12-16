Root Directory: (Clusters)

Entry: (32B)
Name 24B (0xE5 = Deleted, 0x00 = Never used)
File Size 4B
First Cluster 4B (0x0000 = free)

FAT: (4MB)
Next Cluster 4B (0xFFFFFFFF = EOF, 0x00000000 = Free)

WRITE (block 0)
[0x00] = NAME (zeros top 8B)
[0x01] = How many RAM segments for name
[0x02] = Start of RAM
[0x03] = Count (how many bytes)
<0x00> = Status 
<0x01> = File Size (B)

READ (block 1)
[0x00] = NAME
[0x01] = How many RAM segments for name
[0x02] = Start of destination RAM
[0x03] = How many bytes to read (Bytes beyond the file read as 0x00)
<0x00> = Status

STAT (block 2)
[0x00] = NAME
[0x01] = How many RAM segments for name
<0x00> = Status
<0x01> = File Size

LIST (block 3)
[0x00] = Directory Index
<0x00> = Status
<0x01> - <0x06> = NAME
<0x07> = Size

FORMAT (block 4)
[0x00] = 0xDEADBEEF
<0x00> = Status

DELETE (block 5)
[0x00] = NAME
[0x01] = How many RAM segments for name
<0x00> = Status

FREE (block 6)
<0x00> = (or Free Clusters)
<0x01> = (or Total Clusters)


INFO (block 2)