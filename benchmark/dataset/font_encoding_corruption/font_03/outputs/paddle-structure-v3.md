process RGB images and event streams. As exemplified by SpikeDriven Transformer [24-26],transformer architecture is continually optimized to achieve higher recognition accuracy of images and events. Spikformer [28, 29] proposed spiking self-attention and a convolution-attention mixed network to outperform other baselines on both static 2D and dynamic events datasets. However,in the field of 3D vision recognition,there has long been a lack of a universal, simple, and efficient method that can enable SNNs to handle both 3D point cloud and event stream data. Event-driven visual data consist of chronological observations when changes are detected, data at each timestep would be processed sequentially by SNNs' timestep update mechanism. As previous research regards event data as 2D images,we also should consider them as 3D point cloud, namely event cloud.



When employing SNNs for 2D data, the works mentioned above usually expand those static images into a sequential form to im plement the timestep-wise updating strategy of iterative spiking mechanisms, as shown in Figure 1.Specifically,for image data in the shape of [B, C,H, W], where B indicates batch size, C denotes the number of channels, and H and W represent the height and width of the images, respectively. A common approach is to introduce an additional dimension and repeatedly fill identical values along this dimension, resulting in data with the shape[T,B,C,H, W].Here, T is a hyperparameter that determines the number of iterative updates performed at each activation layer in the spiking mechanism. How ever, this conventional strategy poses several challenges for SNNs.First, the most distinct drawback is that the memory size increases by a factor of T compared to the original input, which significantly raises the space complexity and hinders SNNs trained on memorylimited devices. Second, T directly influences the time complexity of spiking algorithms,such as the leaky integrate-and-fire (LiF [10])model,where larger T incurs higher computational latency. Detailed analysis can be found in Section 3.3. Third,while setting T to a small value or even 1 may seem like a solution to the above issues, a single update prevents the network from capturing the neural dynamics inherent in spiking mechanisms. These challenges associated with timestep-wise updating naturally raise a critical question: Is timestep-wise updating truly necessary for improving the learning performance of SNNs? In other words, Alternatively,can neural dynamics be learned through sparse encoding, thereby avoiding the drawbacks of timestep-wise updating?

Point cloud analysis is a widely adopted method for 3D recognition, commonly used in autonomous driving [4], and robotics tasks [3, 5].A point cloud, represented as a collection of points $P\in\mathbb{R}^{N\times D}$ ',typically describes the geometrical structure of objects and scenes. Event streams can be interpreter as 3D point clouds,where spatial coordinates (x, y) and temporal dimension t together form a sparse representation of events in space-time. These 3D points are often distributed in a sparse and uneven manner. Building upon these characteristics, point-based multi-layer perception (MLP) and voxel-based convolution [22] are two popular methods for processing 3D data. Point-based MLP directly operates on raw point clouds, preserving the irregular and sparse nature of the data, e.g., PointNet [11] proposed a unified MLP encoder for tasks ranging from classification to segmentation. PointNet++ [12]expanded this idea further in a hierarchical network to handle both local and global representations. On the other hand, voxel-based convolution discretizes the point cloud into a regular grid, enabling effi cient processing with convolutional architectures. Building on these traditional methods, recent works have explored SNNs for 3D event stream data.For example, MS-ResNet [8], RG-CNN [2], and RM-SNN [27] proposed new methods for convolution-based SNN to process streams. However, some of these innovations rely heavily on specific neural network structures rather than introducing novel spiking mechanisms. For instance, MS-ResNet replaces the standard convolution layers with spiking neurons within residual blocks, which limits its applicability to non-convolutional networks.Although SNNs have achieved competitive performance on both 2D images and 3D event streams,point-based SNNs for 3D data have not achieved the same level of success as convolution-based SNNs.



In this paper, inspired by existing spiking residual connections,we present a novel and simple strategy to address the concerns mentioned above, named Activation-wise Membrane Potential Propagation (AMP2). The main contributions of this paper could be summarized as follows:

•Inspired by existing residual membrane connection between spiking neurons and learnable layers, we introduce direction connections across adjacent neuron layers. Unlike conventional timestep-wise updates, this approach enables neural dynamics to be learned efectively without iterative updates of neurons.



For static data, AMP2 eliminates the need for temporal expansion of inputs, removing the constraints of conventional timestep-wise updates. At the same time, it ensures that all spiking neurons communicate with other layers exclusively through binary spikesignals,preserving the event-driven nature of SNNs.



AMP2 is architecture-agnostic, meaning it can be seamlessly integrated into various SNN architectures without requiring modifications to their underlying structures. It is compatible with existing architectures, including the MLP of PointNet andtheresidualblocksof ResNet.WeevaluateAMP2 on spiking versions of PointNet, PointNet++, and three variants of spiking ResNet, using 3D point cloud datasets (ModelNet40, ShapeNetPart, and 3D Indoor Parsing) and the 3D event stream dataset DVS128 Gesture.



•As far as we are aware, this is the first work to propose a universal strategy for training SNNs from scratch across different 3D data modalities. While most existing 3D SNN studies are limited to single-modality data, such as either point clouds or event streams, we evaluate AMP2 on both 3D point clouds and 3D event streams, including event frames and event points.



## 2 Related Works 

In this section, we review representative SNN works that process 3D event stream for action ecognition. 3D point clouds of objects and scenes will be discussed in this section.



Given a group of event streams containing I events, the event streams E, or equivalently, the event points $\{e_{i}\}_{i=1}^{I}$ , is represented
