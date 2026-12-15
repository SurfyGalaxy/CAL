Root Directory: (Clusters)

Entry: (32B)
Name 24B (0xE5 = Deleted, 0x00 = Never used)
File Size 4B
First Cluster 4B (0x0000 = free)

FAT: (4MB)
Next Cluster 4B (0xFFFFFFFF = occupied last byte)

WRITE (block 0)
[0x00] = NAME (zeros top 8b)
[0x01] = Start of RAM
[0x02] = Count (how many bytes)

READ (block 1)
[0x00] = NAME
[0x01] = Start of destination RAM
[0x02] = How many bytes to read (Bytes beyond the file read as 0x00)